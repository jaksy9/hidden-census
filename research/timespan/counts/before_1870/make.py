"""Europe before 1870: the counts of 1849 to 1861 in the regions of our map.

  python research/timespan/counts/before_1870/make.py           works out counts.csv and places.csv from printed/, by_map.csv, divided.csv and covered.csv
  python research/timespan/counts/before_1870/make.py --check   says only whether they are up to date

Every table must add up to its printed total, or the script stops. Which district lies in which region of today: ../old_maps.py for
Austria, divide.py for eastern Prussia, Lombardy and Venetia, the lists below for the rest. The sources stand in ../sources.csv.
Nothing here changes the map: that is step 3 of docs/plan-timespan.md.
"""
import csv
import io
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import shares  # noqa: E402

OPEN = HERE.parents[3] / "open_map"
counts = [["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]]
places = [["country", "count", "unit", "region_id", "part"]]
EUPEN = 53356                                               # the people of Eupen and Malmedy in 1849, Prussian then, in our Liège now
BORDER = "people, estimate where a border of today cuts old districts"


def table(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def read(name):
    return table(HERE / "printed" / name)


COUNTRY = {r["region_id"]: r["country"] for r in table(OPEN / "regions.csv")}


def add(count, year, number, regions, counted, source, unit=None):
    """regions: a list, or {region: the part of its people that the unit holds}"""
    regions = regions if isinstance(regions, dict) else dict.fromkeys(regions, 1)
    country, = {COUNTRY[r] for r in regions}
    unit = unit or " and ".join(regions)
    counts.append([country, count, year, unit, round(number), counted, "estimate" if "estimate" in counted else "count", source])
    places.extend([country, count, unit, r, p] for r, p in regions.items())


def letters(name):
    """Only the plain letters of a name, to compare it."""
    return "".join(c for c in unicodedata.normalize("NFD", name.lower()) if c.isascii() and c.isalpha())


def adds_up(name, parts, total):
    if sum(parts) != total:
        raise SystemExit(f"{name}: the parts give {sum(parts)}, printed {total}")


def covered(state):
    """Which part of each region lay in this old state. More than 95 % is all of it, less than 5 % nothing. Inside Romania the villages of 1930
    say it, as they divide the districts there and as in part 5: HYDE gave 7.9 instead of 5.1 % of Mehedinți and 88 instead of 73 % of Suceava to Austria."""
    parts = {r["region_id"]: float(r["of_region"]) for r in table(HERE / "covered.csv") if r["state"] == state}
    if state == "Austria":
        parts.update({r["region_id"]: float(r["of_region"]) for r in table(HERE.parent / "eastern_1900" / "covered.csv")
                      if r["region_id"][:3] == "ROU" and r["land"] in ("Hungary", "Bukovina")})
    return {r: 1 if p > .95 else p for r, p in parts.items() if p >= .05}


def russian():
    """Which part of each region lay in the districts of the Russian Empire that part 1 has already used."""
    parts = defaultdict(float)
    for r in table(HERE.parent / "districts_1897.csv"):
        parts[r["region_id"]] += float(r["of_region"] or 0)
    return parts


def divided(rows, state, people, count, year, source, leave_out=()):
    """Add up the districts of Austria or Prussia by region. rows: the shares of the districts. A region is an estimate where the ways
    of dividing them differ by more than a tenth."""
    total, ways = defaultdict(float), defaultdict(lambda: [0.0] * 3)
    for r in rows:
        n = people[r["land"], r["kreis"], r["unit"]]
        total[r["region_id"]] += n * float(r["part"])
        for k, way in enumerate(shares.WAYS):
            ways[r["region_id"]][k] += n * float(r[way])
    parts, east = covered(state), russian()
    for region, n in sorted(total.items()):
        if n and not region.startswith(tuple(leave_out)):
            part = parts.get(region, 1)
            if region[:3] in ("UKR", "LTU"):                    # the borders of part 1 are the better ones here
                part = round(1 - east[region], 3)
            add(count, year, n, {region: part}, BORDER if shares.far_apart(ways[region], n) else "people", source)
    return {(r["land"], r["kreis"], r["unit"]) for r in rows}, total


def austria():
    """The census of 31 October 1857: the civil people who were present. Croatia and Slovenia have tables of their own."""
    people, kreis = {}, {}
    for r in read("austria_1857.csv"):
        n = int(r["people"])
        if int(r["natives_present"]) + int(r["strangers"]) != n:
            raise SystemExit("Austria 1857: " + r["district"])
        (kreis if r["district"] == "Total" else people)[(r["land"], r["kreis"]) if r["district"] == "Total" else (r["land"], r["kreis"], r["district"])] = n
    for (land, k), n in kreis.items():
        found = sum(v for (a, b, _), v in people.items() if (a, b) == (land, k))
        if found != n + 2 * (k == "Chrudim"):                   # the book's own mistake
            raise SystemExit(f"Austria 1857: {k} gives {found}, printed {n}")
    adds_up("Austria 1857", kreis.values(), 37129867)
    done, total = divided(shares.austria_1857(), "Austria", people, "Austria 1857", 1857, "austria1857", ("HRV", "SVN", "MNE", "ITA:Pavia", "POL:Lublin"))
    left = {land for land, *_ in set(people) - done}
    if left != {"Croatian-Slavonian Military Frontier"}:
        raise SystemExit(f"Austria 1857: no region for {left}")


def croatia():
    """The same census, moved to the counties of today by the Croatian Bureau of Statistics. The units are those of HANZE 2."""
    rows = {r["county"]: int(r["1857"]) for r in read("croatia_1857.csv")}
    adds_up("Croatia 1857", [n for c, n in rows.items() if c != "Republika Hrvatska"], rows["Republika Hrvatska"])
    several = {"HRV:Brodsko-Posavska": ["Brodsko-posavska", "Požeško-slavonska"], "HRV:Varaždinska": ["Varaždinska", "Međimurska"], "HRV:Zagrebacka": ["Zagrebačka", "Grad Zagreb"]}
    plain = str.maketrans("čćšžđ", "ccszd")
    ours = {c.lower().translate(plain): c for c in rows}
    regions = defaultdict(dict)
    for r in table(HERE.parent / "hanze" / "places.csv"):
        if r["count"] == "HANZE 2, 1870" and r["region_id"][:3] == "HRV":
            regions[r["unit"]][r["region_id"]] = float(r["part"])
    used = []
    for unit, inside in regions.items():
        names = several.get(unit) or [ours[unit[4:].lower().translate(plain)]]
        used += names
        add("Croatia 1857", 1857, sum(rows[c] for c in names), inside, "people, moved to the counties of today by the statistics office", "dzs2005", unit)
    if sorted([*used, "Republika Hrvatska"]) != sorted(rows):
        raise SystemExit(f"Croatia 1857: {set(rows) - set(used)}")


def slovenia():
    """The same census in the borders of today, by the statistics office. Its later censuses agree with HANZE 2 within 2 %."""
    add("Slovenia 1857", 1857, {int(r["year"]): int(r["people"]) for r in read("slovenia.csv")}[1857], ["SVN:all"], "people", "surs2021")


def poland():
    """The Kingdom of Poland in 1851 by governorate, joined where the borders were moved in 1867, with parts by the people of HYDE.

    The governorate of Augustów reached into Lithuania. Its part there: by the people of the same districts in 1897."""
    people = {r["unit"]: int(r["people"]) for r in read("gotha_1855.csv") if r["land"] == "Kingdom of Poland"}
    total = people.pop("Total")
    adds_up("Poland 1851", people.values(), total)
    for unit, names in (("Warsaw and Radom", ("Varsovie", "La ville de Varsovie", "Radom")), ("Lublin", ("Lublin",))):
        add("Poland 1851", 1851, sum(people[n] for n in names), {r: p for r, p in covered(unit).items() if r[:3] == "POL"}, "people", "gotha1855", unit)
    n = people["Plock"] + people["Augustowo"]
    suwalki = {r["unit"]: int(r["people"]) for r in table(HERE.parent / "printed" / "russia_1897.csv") if r["governorate"] == "Сувалкская губерния"}
    inside, parts = 0, {"LTU:Marijampoles": 0, "LTU:Alytaus": 0}
    for r in table(HERE.parent / "districts_1897.csv"):
        if r["governorate"] == "Сувалкская губерния" and r["region_id"] in parts:
            inside += suwalki[r["unit"]] * float(r["part"])
            parts[r["region_id"]] += float(r["of_region"])
    abroad = inside / (suwalki["TOTAL"] + 553633 + 579592)      # with the governorates of Płock and Łomża in 1897, from Sablin and others 2015
    add("Poland 1851", 1851, n * (1 - abroad), {r: p for r, p in covered("Plock and Augustów").items() if r[:3] == "POL"}, BORDER, "gotha1855", "Plock and Augustów")
    add("Poland 1851", 1851, n * abroad, {r: round(p, 3) for r, p in parts.items()}, BORDER, "gotha1855", "Augustów, the part in Lithuania")


def germany():
    """Prussia at the end of 1849 by Kreis, the other states as the Almanach de Gotha of 1855 has them: 1849 to 1853, only Holstein and Lauenburg 1845."""
    kreise, district = {}, {}
    for r in read("prussia_1849.csv"):
        (district if r["kreis"] == "Total" else kreise)["Prussia", r["district"], r["kreis"]] = int(r["people"])
    for (_, d, _), n in district.items():
        adds_up("Prussia 1849, " + d, [v for (_, a, _), v in kreise.items() if a == d], n)
    adds_up("Prussia 1849", district.values(), 16285013)
    rows = [{**r, "by_land": r["by_town"], "by_hyde": r["by_cells"], "by_places": r["part"]} for r in table(HERE / "divided.csv") if r["land"] == "Prussia"]
    done, east = divided(rows, "Prussia", kreise, "Prussia 1849", 1849, "prussia1851", ("DEU",))
    west = {k[1:]: n for k, n in kreise.items() if k not in done}

    def prussia(*names):
        """A whole district, or 'district: Kreis Kreis' with + for a space. Each only once."""
        found = 0
        for name in names:
            d, _, some = name.partition(": ")
            for k in [k for k in west if k[0] == d and (not some or k[1].replace(" ", "+") in some.split())]:
                found += west.pop(k)
        return found

    state, units = {}, defaultdict(dict)
    for r in read("gotha_1855.csv"):
        year = r["year"] if r["land"] == "Hesse-Kassel" else ""                             # two counts there, the later one counts
        units[r["land"], year][r["unit"]] = int(r["people"])
    for (land, year), parts in units.items():
        if "Total" in parts:
            adds_up(land, [n for u, n in parts.items() if u != "Total"], parts["Total"])
        state[land] = parts
    whole = lambda land: state[land].get("Total") or sum(state[land].values())
    saar = prussia("Trier: Merzig Saarlouis Saarbrücken Ottweiler St.+Wendel")
    wetzlar, belgian = prussia("Coblenz: Wetzlar"), prussia("Aachen: Eupen Malmedy")
    nassau = state["Nassau"]["Hachenbourg"] + state["Nassau"]["Nassau"]
    result = {
        "Baden-Württemberg": whole("Baden") + whole("Württemberg"),
        "Bayern": whole("Bavaria") - state["Bavaria"]["Palatinat"] + state["Saxe-Coburg-Gotha"]["Cobourg"],
        "Nordrhein-Westfalen": prussia("Münster", "Minden", "Arnsberg", "Cöln", "Düsseldorf", "Aachen") + whole("Lippe"),
        "Hessen": state["Hesse-Kassel"]["Hesse électorale"] + whole("Grand Duchy of Hesse") - state["Grand Duchy of Hesse"]["Hesse-rhénane"]
        + state["Hesse-Homburg"]["Hombourg"] + whole("Frankfurt") + state["Waldeck"]["Waldeck"] + whole("Nassau") - nassau + wetzlar,
        "Niedersachsen": whole("Hanover") + whole("Brunswick") - state["Brunswick"]["Blankenbourg"] + whole("Schaumburg-Lippe") + state["Waldeck"]["Pyrmont"]
        + whole("Bremen") + state["Oldenburg"]["Duché d’Oldenbourg"] + state["Oldenburg"]["Seigneurie de Kniphausen"],
        "Mecklenburg-Vorpommern": whole("Mecklenburg-Schwerin") + whole("Mecklenburg-Strelitz") + prussia("Stralsund") + east["DEU:Mecklenburg-Vorpommern"],
        "Brandenburg": prussia("Potsdam", "Merseburg: Liebenwerda Schweinitz") + east["DEU:Brandenburg"],
        "Sachsen": whole("Saxony") + prussia("Merseburg: Torgau Delitsch") + east["DEU:Sachsen"],
        "Sachsen-Anhalt": prussia("Magdeburg", "Merseburg") + whole("Anhalt-Dessau") + whole("Anhalt-Köthen") + whole("Anhalt-Bernburg") + state["Brunswick"]["Blankenbourg"],
        "Thüringen": prussia("Erfurt") + whole("Saxe-Weimar-Eisenach") + whole("Saxe-Meiningen") + whole("Saxe-Altenburg") + state["Saxe-Coburg-Gotha"]["Gotha"]
        + whole("Schwarzburg-Rudolstadt") + whole("Schwarzburg-Sondershausen") + whole("Reuss")}
    for region, n in result.items():
        add("Germany 1849 to 1853", 1850, n, ["DEU:" + region], "people", "gotha1855")
    rhine = prussia("Coblenz", "Trier") + state["Bavaria"]["Palatinat"] + state["Grand Duchy of Hesse"]["Hesse-rhénane"] + state["Oldenburg"]["Principauté de Birkenfeld"]
    add("Germany 1849 to 1853", 1850, saar, {"DEU:Saarland": .9}, "people", "prussia1851", "the Prussian Saarland")
    add("Germany 1849 to 1853", 1850, rhine + state["Hesse-Homburg"]["Meisenheim"] + nassau, {"DEU:Rheinland-Pfalz": 1, "DEU:Saarland": .1}, "people", "gotha1855",
        "Rheinland-Pfalz with the Bavarian Saarland")
    north = sum(state["Duchies of Denmark"][u] for u in ("Holstein", "Lauenbourg")) + whole("Hamburg") + whole("Lübeck") + state["Oldenburg"]["Principauté de Lubeck"]
    add("Germany 1849 to 1853", 1850, north, {"DEU:Schleswig-Holstein": round(1 - covered("Schleswig")["DEU:Schleswig-Holstein"], 3)}, "people", "gotha1855",
        "Holstein, Lauenburg, Hamburg and Lübeck")
    if west:
        raise SystemExit(f"Prussia 1849: no region for {west}")
    if belgian != EUPEN:
        raise SystemExit("Prussia 1849: Eupen and Malmedy")
    return state


def neighbours(state):
    """Denmark without Schleswig, Norway, Switzerland, Belgium, Luxembourg and Greece, from the same almanac. The Cyclades (138,621) are left out: our region also holds islands that were Ottoman."""
    d = state["Denmark"]
    add("Denmark 1850", 1850, d["Copenhague"] + d["Sélande et Moeen"] + d["Bornholm"] + d["Lolland-Falster"], ["DNK:Hovedstaden", "DNK:Sjælland"], "people", "gotha1855")
    add("Denmark 1850", 1850, d["Fuhnen et Langeland"] + d["Jutland"], {"DNK:Midtjylland": 1, "DNK:Nordjylland": 1, "DNK:Syddanmark": .75}, "people", "gotha1855")
    norway = "Østfold Akershus Hedmark Oppland Buskerud Vestfold Telemark Aust-Agder Vest-Agder Rogaland Hordaland Sogn+og+Fjordane Møre+og+Romsdal Sør-Trøndelag Nord-Trøndelag Nordland".split()
    names = [u for u in state["Norway"] if u != "Total"]
    for region, unit in zip(norway, names):
        add("Norway 1845", 1845, state["Norway"][unit], ["NOR:" + region.replace("+", " ")], "people", "gotha1855")
    add("Norway 1845", 1845, state["Norway"][names[-1]], ["NOR:Troms", "NOR:Finnmark"], "people", "gotha1855")
    swiss = ("Zürich Bern Luzern Uri Schwyz Obwalden Nidwalden Glarus Zug Fribourg Solothurn Basel-Stadt Basel-Landschaft Schaffhausen Appenzell+Ausserrhoden "
             "Appenzell+Innerrhoden St.+Gallen Graubünden Aargau Thurgau Ticino Vaud Valais Neuchâtel Genève").split()
    for region, unit in zip(swiss, [u for u in state["Switzerland"] if u != "Total"], strict=True):
        add("Switzerland 1850", 1850, state["Switzerland"][unit], ["CHE:" + region.replace("+", " ")] + ["CHE:Jura"] * (region == "Bern"), "people", "gotha1855")
    belgian = {"Anvers": ["Antwerp"], "Brabant": ["Flemish Brabant", "Walloon Brabant"], "Flandre occidentale": ["West Flanders"], "Flandre orientale": ["East Flanders"],
               "Hainaut": ["Hainaut"], "Limbourg": ["Limburg"], "Luxembourg": ["Luxembourg"], "Namur": ["Namur"]}
    for unit, regions in belgian.items():
        add("Belgium 1849", 1849, state["Belgium"][unit], ["BEL:" + r for r in regions], "people", "gotha1855")
    liege = state["Belgium"]["Liège"]
    add("Belgium 1849", 1849, liege, {"BEL:Liege": round(liege / (liege + EUPEN), 3)}, "people", "gotha1855")
    add("Luxembourg 1851", 1851, whole_of(state["Luxembourg"]), ["LUX:Diekirch", "LUX:Grevenmacher", "LUX:Luxembourg"], "people", "gotha1855")
    greek = {"Stereá Elláda": ["Attique et Béotie", "Eubée", "Phthiotide et Phocide"], "Dytiki Ellada": ["Acarnanie et Etolie", "Achaïe et Elide"],
             "Peloponnisos": ["Argolide et Corinthe", "Arcadie", "Messénie", "Laconie"]}
    for region, units in greek.items():
        add("Greece 1852", 1852, sum(state["Greece"][u] for u in units), ["GRC:" + region], "people", "gotha1855")


def whole_of(parts):
    return parts.get("Total") or sum(parts.values())


def spain():
    """The census of 1857 by province. The Canaries are not on our map, so the people added for them do not matter either."""
    people = {r["province"]: int(r["people"]) for r in read("spain_1857.csv")}
    total, elsewhere, provinces = people.pop("Total"), people.pop("More people of the Canaries, not placed"), people.pop("Total of the provinces")
    adds_up("Spain 1857", people.values(), provinces)
    adds_up("Spain 1857", [provinces, elsewhere], total)
    ours = {letters(r[4:]): r for r in COUNTRY if r[:3] == "ESP"}
    names = {"Coruña": "La Coruña", "Vizcaya": "Bizkaia", "Santander": "Cantabria", "Logroño": "La Rioja", "Oviedo": "Asturias", "Guipúzcoa": "Gipuzkoa"}
    del people["Canárias"]
    for province, n in people.items():
        add("Spain 1857", 1857, n, [ours[letters(names.get(province, province))]], "people", "spain1857")
    if len({p[3] for p in places if p[1] == "Spain 1857"}) != len(people):
        raise SystemExit("Spain 1857: two provinces in one region")


def italy():
    """The first census of the Kingdom, at the end of 1861, by circondario; the Papal State in 1853. Venetia, the rest of Lombardy,
    Trento, Bolzano, Trieste and Gorizia: austria(). Provinces that share a circondario stay together. A part such as Latina*.35 is
    the one of open_map/places.csv, provinces 1800."""
    regions = {
        "Torino": "Torino Pinerolo Susa Ivrea", "Aosta": "Aosta", "Cuneo": "Cuneo Alba Mondovì Saluzzo", "Alessandria, Asti": "Alessandria Acqui Casale+Monferrato Novi+Ligure Tortona Asti",
        "Biella": "Biella", "Vercelli": "Vercelli Valsesia",
        "Novara, Verbano-Cusio-Ossola": "Novara Ossola Pallanza", "Savona": "Savona Albenga", "Imperia": "Porto+Maurizio San+Remo",
        "Genova, La Spezia": "Genova Chiavari Levante", "Pavia, Piacenza": "Pavia Lomellina Voghera Bobbio Piacenza Fiorenzuola", "Parma": "Parma Borgo+San+Donnino Borgotaro",
        "Modena": "Modena Mirandola Pavullo+nel+Frignano", "Reggio Emilia": "Reggio+nell'Emilia Guastalla", "Bologna": "Bologna Imola Vergato",
        "Ferrara": "Ferrara Cento Comacchio", "Ravenna": "Ravenna Faenza Lugo", "Forlì-Cesena": "Forlì Cesena Rocca+San+Casciano", "Rimini": "Rimini",
        "Massa-Carrara": "Massa+e+Carrara Pontremoli", "Lucca, Pistoia": "Lucca Castelnuovo+di+Garfagnana Pistoia", "Firenze, Prato": "Firenze San+Miniato",
        "Pisa, Livorno": "Pisa Volterra Livorno Isola+d'Elba", "Arezzo": "Arezzo", "Siena": "Siena Montepulciano", "Grosseto": "Grosseto",
        "Pesaro e Urbino": "Pesaro Urbino", "Ancona": "Ancona", "Macerata": "Macerata Camerino", "Fermo": "Fermo", "Ascoli Piceno": "Ascoli+Piceno",
        "Perugia": "Perugia Fuligno Spoleto", "Terni": "Terni Orvieto", "Rieti": "Rieti Cittaducale", "L'Aquila": "Aquila+degli+Abruzzi Avezzano Solmona",
        "Teramo, Pescara, Chieti": "Teramo Penne Chieti Lanciano Vasto", "Campobasso": "Campobasso Larino", "Isernia": "Isernia", "Foggia": "Foggia Bovino San+Severo",
        "Benevento": "Benevento Cerreto+Sannita San+Bartolomeo+in+Galdo", "Avellino": "Avellino Ariano Sant'Angelo+de'+Lombardi",
        "Napoli": "Napoli Casoria Castellammare+di+Stabia Pozzuoli Nola", "Caserta, Latina*.35": "Caserta Piedimonte+d'Alife Gaeta", "Frosinone*.4": "Sora",
        "Salerno": "Salerno Campagna Sala+Consilina Vallo+della+Lucania", "Potenza, Matera": "Potenza Lagonegro Melfi Matera",
        "Bari, Barletta-Andria-Trani, Brindisi*.11": "Bari+delle+Puglie Altamura Barletta", "Lecce, Taranto, Brindisi*.89": "Lecce Gallipoli Brindisi Taranto",
        "Cosenza": "Cosenza Castrovillari Paola Rossano", "Catanzaro, Crotone, Vibo Valentia": "Catanzaro Cotrone Nicastro Monteleone+di+Calabria",
        "Reggio Calabria": "Reggio Palme Geraci", "Palermo": "Palermo Cefalù Corleone Termini+Imerese", "Messina": "Messina Castroreale Mistretta Patti",
        "Catania": "Catania Acireale Caltagirone", "Enna": "Nicosia Piazza+Armerina", "Caltanissetta": "Caltanissetta Terranuova+di+Sicilia", "Siracusa": "Siracusa Noto",
        "Ragusa": "Modica", "Agrigento": "Girgenti Bivona Sciacca", "Trapani": "Trapani Alcamo Mazara+del+Vallo",
        "Cagliari, Carbonia-Iglesias, Medio Campidano, Oristrano": "Cagliari Iglesias Oristano", "Nuoro, Ogliastra": "Nuoro Lanusei",
        "Sassari, Olbia-Tempio": "Sassari Alghero Ozieri Tempio+Pausania"}
    rows, people, province = read("italy_1861.csv"), {}, defaultdict(int)
    for r in rows:
        if r["district"] != "Total":
            people[r["district"]] = int(r["people"])
            province[r["province"]] += int(r["people"])
    for r in rows:
        if r["district"] == "Total":
            adds_up("Italy 1861, " + r["province"], province.values() if r["province"] == "Kingdom of Italy" else [province[r["province"]]], int(r["people"]))
    for names, districts in regions.items():
        add("Italy 1861", 1861, sum(people.pop(d.replace("+", " ")) for d in districts.split()), {"ITA:" + r.partition("*")[0]: float(r.partition("*")[2] or 1) for r in names.split(", ")}, "people", "italy1861")
    lombardy = ("Abbiategrasso Bergamo Breno Brescia Casalmaggiore Castiglione+delle+Stiviere Chiari Clusone Como Crema Cremona Gallarate Lecco Lodi Milano Monza Salò "
                "Sondrio Treviglio Varese Verolanuova").replace("+", "_").split()
    if {p.replace(" ", "_") for p in people} != set(lombardy):
        raise SystemExit(f"Italy 1861: {set(people) ^ {x.replace('_', ' ') for x in lombardy}}")
    pope = {r["delegation"]: int(r["people"]) for r in read("papal_state_1853.csv")}
    total = pope.pop("Total")
    adds_up("Papal State 1853", pope.values(), total)
    add("Papal State 1853", 1853, pope.pop("Viterbo"), ["ITA:Viterbo"], "people", "kolb1865")
    add("Papal State 1853", 1853, sum(pope.values()), {"ITA:Roma": 1, "ITA:Frosinone": .6, "ITA:Latina": .65}, "people", "kolb1865")


def france():
    """The census of 1851 by department and arrondissement, in the departments of today. Savoy and Nice joined France in 1860: 1861."""
    rows = read("france_1851.csv")
    whole = {r["department"]: int(r["people_1851"] or 0) for r in rows if not r["arrondissement"]}
    adds_up("France 1851", [n for d, n in whole.items() if d != "FRANCE"], whole["FRANCE"])
    part = {r["arrondissement"]: int(r["people_1851"] or 0) for r in rows if r["arrondissement"]}
    later = {r["department"]: int(r["people_1861"]) for r in rows if not r["arrondissement"] and r["people_1861"]}
    del whole["FRANCE"]
    old = {letters(r["unit"]): [] for r in table(OPEN / "places.csv") if (r["country"], r["count"]) == ("France", "1801")}
    for r in table(OPEN / "places.csv"):
        if (r["country"], r["count"]) == ("France", "1801"):
            old[letters(r["unit"])].append(r["region_id"])
    moved = {"MEURTHE": part["BRIEY"] - part["CHATEAU-SALINS"] - part["SARREBOURG"], "MOSELLE": part["CHATEAU-SALINS"] + part["SARREBOURG"] - part["BRIEY"], "VAR": -part["GRASSE"]}
    for department, n in whole.items():
        if department in later:
            region = {"ALPES-MARITIMES": "Alpes-Maritimes", "SAVOIE": "Savoie", "SAVOIE(HAUTE-)": "Haute-Savoie"}[department]
            add("France 1861", 1861, later[department], ["FRA:" + region], "people", "insee_rec")
        else:
            name, _, first = department.partition("(")                                      # ALPES(BASSES-) is Basses-Alpes
            add("France 1851", 1851, n + moved.get(department, 0), old[letters(first + name)], "people", "insee_rec")
    if len({p[3] for p in places if p[1].startswith("France")}) != 96:
        raise SystemExit("France: a department is missing")


def main(check):
    austria()
    croatia()
    slovenia()
    poland()
    neighbours(germany())
    spain()
    italy()
    france()
    for name, rows in (("counts.csv", counts), ("places.csv", places)):
        text = io.StringIO()
        csv.writer(text, lineterminator="\n").writerows(rows)
        if not check:
            (HERE / name).write_text(text.getvalue(), encoding="utf-8")
        elif (HERE / name).read_text(encoding="utf-8") != text.getvalue():
            raise SystemExit("not up to date: " + name)
    print(f"{len(counts) - 1} numbers in {len({p[3] for p in places[1:]})} regions, every table adds up to its printed total")


if __name__ == "__main__":
    main("--check" in sys.argv)
