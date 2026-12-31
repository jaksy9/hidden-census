"""Which of our regions lie in which unit of HANZE 2? Used by make.py, needs nothing but Python.

By the beginning of the code where a region of ours is a whole branch of the codes (such as DE1 for Baden-Württemberg),
by the name where both have the same regions, and by hand for the rest. Large cities with a code of their own belong
to the region around them, because on our map they lie in it (looked up in open_map/cells.csv.gz).
England and Portugal are left out: there our regions are old counties and districts that the units cut
(../censuses/british_districts.py and portugal.py).
"""
import re
import unicodedata

LAND = dict(zip("AL AT BE BG CH CZ DE DK EE EL ES FI FR HR HU IS IT LT LV MK MT NL NO PL RO RS SE SI SK SM XK BA AD LI LU ME".split(),
                "ALB AUT BEL BGR CHE CZE DEU DNK EST GRC ESP FIN FRA HRV HUN ISL ITA LTU LVA MKD MLT NLD NOR POL ROU SRB SWE SVN SVK SMR KOS BIH AND LIE LUX MNE".split()))
WHOLE = {"LVA", "MKD", "MLT", "SVN"}        # our map has one region for the whole country
LEFT_OUT = {"CY": "not on our map", "MC": "not on our map", "IM": "not on our map", "IE": "the statistics office has every county, see ../censuses/",
            "PT": "our regions are districts, the units cut them, see portugal.py", "UKC": "England", "UKD": "England", "UKE": "England", "UKF": "England",
            "UKG": "England", "UKH": "England", "UKI": "England", "UKJ": "England", "UKK": "England"}
BRANCH = {
    "AUT": "Burgenland AT11|Niederösterreich AT12 AT13|Kärnten AT21|Steiermark AT22|Oberösterreich AT31|Salzburg AT32|Tirol AT33|Vorarlberg AT34",
    "BEL": "Antwerp BE21|Limburg BE22|East Flanders BE23|Flemish Brabant BE24 BE10|West Flanders BE25|Walloon Brabant BE31|Hainaut BE32|Liege BE33|"
           "Luxembourg BE34|Namur BE35",
    "NLD": "Groningen NL11|Friesland NL12|Drenthe NL13|Overijssel NL21|Gelderland NL22|Flevoland NL23|Utrecht NL31|Noord-Holland NL32|Zuid-Holland NL33|"
           "Zeeland NL34|Noord-Brabant NL41|Limburg NL42",
    "POL": "Łódź PL11|Masovian PL12|Lesser Poland PL21|Silesian PL22|Lublin PL31|Subcarpathian PL32|Świętokrzyskie PL33|Podlachian PL34|Greater Poland PL41|"
           "West Pomeranian PL42|Lubusz PL43|Lower Silesian PL51|Opole PL52|Kuyavian-Pomeranian PL61|Warmian-Masurian PL62|Pomeranian PL63",
    "GRC": "Anatoliki Makedonia kai Thraki EL11|Kentriki Makedonia EL12|Dytiki Makedonia EL13|Thessalia EL14|Ipeiros EL21|Ionioi Nisoi EL22|Dytiki Ellada EL23|"
           "Stereá Elláda EL24 EL30|Peloponnisos EL25|Voreio Aigaio EL41|Notio Aigaio EL42|Kriti EL43",
    "DEU": "Baden-Württemberg DE1|Bayern DE2|Brandenburg DE4 DE3|Hessen DE7|Mecklenburg-Vorpommern DE8|Niedersachsen DE9 DE5|Nordrhein-Westfalen DEA|"
           "Rheinland-Pfalz DEB|Saarland DEC|Sachsen DED|Sachsen-Anhalt DEE|Schleswig-Holstein DEF DE6|Thüringen DEG",
    "DNK": "Hovedstaden DK01|Sjælland DK02|Syddanmark DK03|Midtjylland DK04|Nordjylland DK05",
    "ESP": "Baleares ES53",
}
CODE = r"((?: [A-Z]{2}[0-9A-Z]{1,2})+)$"
BRANCH = {c: {code: f"{c}:{re.sub(CODE, '', x)}" for x in text.split("|") for code in re.search(CODE, x)[1].split()} for c, text in BRANCH.items()}
HAND = {
    # other spelling, or a city inside the region around it
    "BG411": "BGR:Sofia", "BG412": "BGR:Sofia", "CH022": "CHE:Fribourg", "CZ010": "CZE:Středočeský", "CZ063": "CZE:Vysočina", "ES111": "ESP:La Coruña",
    "ES113": "ESP:Orense", "ES212": "ESP:Gipuzkoa", "ES213": "ESP:Bizkaia", "ES512": "ESP:Gerona", "ES513": "ESP:Lérida", "ES521": "ESP:Alicante",
    "ES522": "ESP:Castellón", "ES523": "ESP:Valencia", "FR102": "FRA:Seien-et-Marne", "FR422": "FRA:Haute-Rhin", "ITC20": "ITA:Aosta",
    "ITC4D": "ITA:Monza e Brianza", "ITF65": "ITA:Reggio Calabria", "ITG28": "ITA:Oristrano", "ITH10": "ITA:Bolzano", "ITH53": "ITA:Reggio Emilia",
    "HU101": "HUN:Pest", "NO011": "NOR:Akershus", "HR041": "HRV:Zagrebacka", "RO321": "ROU:Ilfov", "SM000": "SMR:Domagnano",
    "FI193": "FIN:Central Finland", "FI194": "FIN:Southern Ostrobothnia", "FI195": "FIN:Ostrobothnia", "FI1B1": "FIN:Uusimaa", "FI1C1": "FIN:Finland Proper",
    "FI1C2": "FIN:Tavastia Proper", "FI1C5": "FIN:South Karelia", "FI1D1": "FIN:Southern Savonia", "FI1D2": "FIN:Northern Savonia",
    "FI1D3": "FIN:North Karelia", "FI1D5": "FIN:Central Ostrobothnia", "FI1D6": "FIN:Northern Ostrobothnia", "FI1D7": "FIN:Lapland",
    "SE312": "SWE:Dalarna", "SK041": "SVK:Prešov", "LT006": "LTU:Šiauliai", "LT008": "LTU:Telšiai",
    # regions that our map has joined with a neighbour: where the main town lies
    "AL012": "ALB:Tiranë", "HR046": "HRV:Varaždinska", "HR049": "HRV:Brodsko-Posavska", "RS110": "SRB:Grad Beograd", "RS216": "SRB:Pomoravski", "RS126": "SRB:Srednje-Banatski",
    # one unit, several regions
    "FI200": "ALD:Eckerö|ALD:Föglö|ALD:Jomala|ALD:Kumlinge|ALD:Lemland|ALD:Lumparland",
    "AD000": "AND:Encamp|AND:La Massana|AND:Ordino|AND:Sant Julià de Lòria", "LI000": "LIE:Eschen|LIE:Triesenberg",
    "LU000": "LUX:Diekirch|LUX:Grevenmacher|LUX:Luxembourg", "ME000": "MNE:Cetinje|MNE:Kolašin|MNE:Nikšic|MNE:Pljevlja|MNE:Plužine|MNE:Podgorica",
    "EE001": "EST:Harju", "EE004": "EST:Hiiu|EST:Lääne|EST:Pärnu|EST:Saare", "EE006": "EST:Järva|EST:Lääne-Viru|EST:Rapla", "EE007": "EST:Ida-Viru",
    "EE008": "EST:Jõgeva|EST:Põlva|EST:Tartu|EST:Valga|EST:Viljandi|EST:Võru",
    "IS001": "ISL:Höfuðborgarsvæði|ISL:Reykjavík",
    "IS002": "ISL:Austurland|ISL:Norðurland eystra|ISL:Norðurland vestra|ISL:Suðurland|ISL:Suðurnes|ISL:Vestfirðir|ISL:Vesturland",
    "XK001": "KOS:Uroševac|KOS:Kačanik|KOS:Štimlje|KOS:Štrpce", "XK002": "KOS:Đakovica|KOS:Orahovac|KOS:Dečani",
    "XK003": "KOS:Gnjilane|KOS:Kosovska Kamenica|KOS:Vitina",
    "XK004": "KOS:Kosovska Mitrovica|KOS:Leposavić|KOS:Srbica|KOS:Vučitrn|KOS:Zubin Potok|KOS:Zvečan", "XK005": "KOS:Peć|KOS:Istok|KOS:Klina",
    "XK006": "KOS:Priština|KOS:Glogovac|KOS:Kosovo Polje|KOS:Lipljan|KOS:Novo Brdo|KOS:Obilić|KOS:Podujevo",
    "XK007": "KOS:Prizren|KOS:Dragaš|KOS:Mališevo|KOS:Suva Reka",
    "BA011": "BIH:Una-Sana", "BA012": "BIH:Doboj", "BA013": "BIH:Tuzla", "BA014": "BIH:Zenica-Doboj", "BA015": "BIH:Foča|BIH:Sarajevo-romanija",
    "BA016": "BIH:Central Bosnia", "BA017": "BIH:Herzegovina-Neretva", "BA018": "BIH:West Herzegovina", "BA019": "BIH:Sarajevo", "BA01A": "BIH:West Bosnia",
    "BA021": "BIH:Banja Luka", "BA022": "BIH:Bijeljina|BIH:Vlasenica", "BA023": "BIH:Doboj", "BA024": "BIH:Foča|BIH:Sarajevo-romanija",
    "BA025": "BIH:Banja Luka", "BA026": "BIH:Trebinje", "BA030": "BIH:Doboj",
    "UKL11": "WAL:Anglesey", "UKL12": "WAL:Gwynedd", "UKL13": "WAL:Conwy|WAL:Denbighshire", "UKL14": "WAL:Carmarthenshire|WAL:Ceredigion|WAL:Pembrokeshire",
    "UKL15": "WAL:Merthyr Tydfil|WAL:Rhondda, Cynon, Taff", "UKL16": "WAL:Blaenau Gwent|WAL:Caerphilly|WAL:Torfaen",
    "UKL17": "WAL:Bridgend|WAL:Neath Port Talbot", "UKL18": "WAL:Swansea", "UKL21": "WAL:Monmouthshire|WAL:Newport",
    "UKL22": "WAL:Cardiff|WAL:Vale of Glamorgan", "UKL23": "WAL:Flintshire|WAL:Wrexham", "UKL24": "WAL:Powys",
    "UKM21": "SCO:Angus|SCO:Dundee", "UKM22": "SCO:Clackmannanshire|SCO:Fife", "UKM23": "SCO:East Lothian|SCO:Midlothian", "UKM24": "SCO:Scottish Borders",
    "UKM25": "SCO:Edinburgh", "UKM26": "SCO:Falkirk", "UKM27": "SCO:Perthshire and Kinross|SCO:Stirling", "UKM28": "SCO:West Lothian",
    "UKM32": "SCO:Dumfries and Galloway", "UKM34": "SCO:Glasgow", "UKM35": "SCO:East Renfrewshire|SCO:Inverclyde|SCO:Renfrewshire",
    "UKM36": "SCO:North Lanarkshire", "UKM37": "SCO:South Ayrshire", "UKM38": "SCO:South Lanarkshire", "UKM50": "SCO:Aberdeen|SCO:Aberdeenshire",
    "UKM64": "SCO:Eilean Siar", "UKM65": "SCO:Orkney", "UKM66": "SCO:Shetland Islands",
}
# these units cut our regions, so they stay together
WEST = ("SCO:Argyll and Bute|SCO:East Ayrshire|SCO:East Dunbartonshire|SCO:Highland|SCO:Moray|SCO:North Ayshire|SCO:West Dunbartonshire")
HAND |= dict.fromkeys(("UKM31", "UKM33", "UKM61", "UKM62", "UKM63"), WEST) | dict.fromkeys(("UKN01", "UKN02", "UKN03", "UKN04", "UKN05"), "IRL:Ulster, north-east")


def plain(name):
    name = re.sub(r"\b(s län|län|kraj|županija|oblast|apskritis)\b", "", name)
    for a, b in (("ł", "l"), ("Ł", "L"), ("ø", "o"), ("đ", "d"), ("Đ", "D"), ("æ", "ae"), ("ß", "ss")):
        name = name.replace(a, b)
    name = re.sub("[^a-z]", "", unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower())
    # the same region as an adjective or in another case: Bačka and Bački, Kauno and Kauno
    return re.sub("(ska|ski)$", "sk", re.sub("(cka|cki)$", "ck", name))


def match(units, regions):
    """{code: (our regions, how)}. Stops at a unit that nobody has placed."""
    out = {}
    names = {}
    for r in regions:
        names.setdefault(r[:3], {})[plain(r[4:])] = r
    for code, name in units:
        if any(code.startswith(p) for p in LEFT_OUT):
            continue
        land = LAND.get(code[:2])
        branch = [r for p, r in BRANCH.get(land, {}).items() if code.startswith(p)]
        key = plain(name)
        same = [names.get(land, {})[k] for k in (key, re.sub("s$", "", key)) if k in names.get(land, {})]
        if land in WHOLE:
            out[code] = (land + ":all",), "the whole country"
        elif code in HAND:
            out[code] = tuple(HAND[code].split("|")), "by hand"
        elif branch:
            out[code] = tuple(branch), "code"
        elif same:
            out[code] = (same[0],), "name"
        else:
            raise SystemExit(f"nobody has placed {code} {name}")
        wrong = [r for r in out[code][0] if r not in regions]
        if wrong or len(out[code][0]) != len(set(out[code][0])):
            raise SystemExit(f"{code} {name}: {out[code]}")
    return out
