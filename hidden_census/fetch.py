"""Reads the printed tables straight from the original files. No AI is involved in this step.

Tables whose reuse terms are open are already in `data/`. The others are downloaded from their source
and written to `data/local/`, which git ignores.
"""
from __future__ import annotations

import io
import re
import struct
import urllib.request

import pandas as pd

from . import data

URL = {
    "broadberry_medieval": "https://warwick.ac.uk/fac/soc/economics/seminars/seminars/conferences/venice3/programme/english_medieval_population.pdf",
    "wrigley": "https://www.campop.geog.cam.ac.uk/research/occupations/outputs/preliminary/paper9.pdf",
    "broadberry_guan": "https://ora.ox.ac.uk/objects/uuid:e476fa36-62c7-4e27-b3df-b47073a5e26c/files/rk3569662j",
    "ni": "https://pure.rug.nl/ws/files/135977939/Complete_thesis.pdf",
    "insee": "https://www.insee.fr/fr/statistiques/fichier/2591293/TERR_T86.dbf",
    "perez_garcia": "https://ifc.dpz.es/recursos/publicaciones/23/68/01seccion1.pdf",
}

# Sites that keep programs out: open the page yourself and save the file under this name in data/local/cache/
BY_HAND = {
    "mariella": "https://www.researchgate.net/publication/345670919_A_Reconstruction_of_the_Italian_Provincial_Population",
    "paping": "https://pure.rug.nl/ws/portalfiles/portal/15865622/articlesardinie21sep2014.pdf",
}


class ByHand(Exception):
    """The file has to be downloaded by a person."""


def download(key: str) -> bytes:
    """One polite request. The file is kept, so a second run does not ask again."""
    f = data.LOCAL / "cache" / key
    if not f.exists():
        if key in BY_HAND:
            raise ByHand(f"please download the PDF from {BY_HAND[key]} and save it as {f}")
        f.parent.mkdir(parents=True, exist_ok=True)
        q = urllib.request.Request(URL[key], headers={"User-Agent": "hidden-census (research, one download per file)"})
        with urllib.request.urlopen(q, timeout=120) as r:
            f.write_bytes(r.read())
    return f.read_bytes()


def pdf_lines(key: str, pages: list[int]) -> list[str]:
    import pypdfium2

    d = pypdfium2.PdfDocument(io.BytesIO(download(key)))
    return [x.strip() for p in pages for x in d[p - 1].get_textpage().get_text_range().splitlines()]


def _long(rows: list[tuple[str, int, float]]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["unit", "year", "people"]).astype({"people": "int64"})


def england() -> pd.DataFrame:
    """1086 to 1600: Broadberry, Campbell and van Leeuwen 2010, table 8B. 1761 and 1801: Wrigley, table 5."""
    rows = []
    for line in pdf_lines("broadberry_medieval", [25]):
        m = re.match(r"([A-Z][A-Za-z ,]+?) ((?:[*(]?[\d,]{4,}\)?|—)(?: (?:[*(]?[\d,]{4,}\)?|—)){3})$", line)
        if m and m[1] not in ("ENGLAND", "County"):
            for y, x in zip((1086, 1290, 1377, 1600), m[2].split()):
                if x != "—" and "(" not in x:
                    rows.append((m[1], y, int(re.sub(r"\D", "", x))))
    for line in pdf_lines("wrigley", [31]):
        m = re.match(r"([A-Z][A-Za-z ,]+?) (\d{4,6}(?: \d{4,6}){4}) \d", line)
        if m and m[1] not in ("England", "County"):
            for y, x in zip((1761, 1771, 1781, 1791, 1801), m[2].split()):
                if y in (1761, 1801):
                    rows.append((m[1], y, int(x)))
    d = _long(rows)
    d["unit"] = d.unit.str.replace(r"Yorkshire, .R", "Yorkshire", regex=True)
    return d.groupby(["unit", "year"], as_index=False).people.sum()


def china() -> pd.DataFrame:
    """c.1400, c.1580, c.1770, c.1850: Broadberry and Guan 2026, tables A2 to A5, in units of 0.1 million."""
    name = {"Zheijiang": "Zhejiang", "Hebei": "Zhili", "Shaanxi": "Shaanxi & Gansu", "Gansu": "Shaanxi & Gansu"}
    keep = set(data.units("China").index)
    rows, year = [], None
    for line in pdf_lines("broadberry_guan", [13, 14, 15, 16]):
        if m := re.search(r"c\.(1080|1400|1580|1770|1850)\.", line):
            year = int(m[1])
        if line.startswith("Table A6"):
            break
        m = re.match(r"([A-Z][a-z]+)((?: \d+\.\d)+)$", line)
        if not m or not year or year == 1080:
            continue
        unit, x = name.get(m[1], m[1]), m[2].split()
        if unit in keep:  # land, people, land per person; where the land is not printed, people come first
            rows.append((unit, year, round(float(x[1] if len(x) == 3 else x[0]) * 1e6)))
    return _long(rows).groupby(["unit", "year"], as_index=False).people.sum()


def china_qing() -> pd.DataFrame:
    """1776, 1820, 1851: Cao Shuji, as printed by Ni Yuping, table 1.1."""
    keep = set(data.units("China 1776-1851").index)
    rows = []
    for line in pdf_lines("ni", [28, 29]):
        m = re.match(r"([A-Z][a-z]+) (\d{5,9}(?: \d{5,9}){5})$", line)
        if m and m[1] in keep:
            for y, x in zip((1644, 1776, 1820, 1851, 1880, 1910), m[2].split()):
                if y in (1776, 1820, 1851):  # 1644 is left out: its rows do not add up to the printed total
                    rows.append((m[1], y, int(x)))
    return _long(rows)


def french_name(s: str) -> str:
    """VIENNE(HAUTE-) -> Haute-Vienne"""
    if m := re.match(r"(.+?)\s*\((.+?)-?\)$", s):
        s = f"{m[2]}-{m[1]}"
    small = {"de", "du", "et", "des", "la", "d"}
    return "-".join(w.lower() if w.lower() in small else w.capitalize() for w in s.split("-"))


def france() -> pd.DataFrame:
    """1801 to 1836, 86 departments: Insee, table T86 (Statistique generale de la France).

    Tarn-et-Garonne has no number for 1801: it was cut out of its neighbours in 1808."""
    b = download("insee")
    n, head, size = struct.unpack("<IHH", b[4:12])
    fields, i = [], 32
    while b[i] != 13:
        fields.append((b[i:i + 11].split(b"\0")[0].decode(), b[i + 16]))
        i += 32
    years = {"V173": 1801, "V174": 1811, "V175": 1821, "V176": 1831, "V177": 1836}
    rows = []
    for k in range(n):
        r, j, d = b[head + k * size:head + (k + 1) * size], 1, {}
        for f, w in fields:
            d[f] = r[j:j + w].decode("cp850").strip()
            j += w
        if d["V6"] != "FRANCE":
            rows += [(french_name(d["V6"]), y, int(d[v])) for v, y in years.items() if int(d[v])]
    return _long(rows)


def italy() -> pd.DataFrame:
    """1774 to 1861, 69 provinces in the borders of 1911: Mariella, Postigliola and Rota 2020, table A1.

    The table is partly calculated: numbers between two counts lie on a line (see their table 1).
    """
    years = (1774, 1782, 1791, 1801, 1821, 1831, 1841, 1851, 1861)
    full = {"Calabria": "Reggio Calabria", "Carrara": "Massa Carrara", "Maurizio": "Porto Maurizio"}  # names on two lines
    rows = []
    for line in pdf_lines("mariella", [21, 22, 23]):
        m = re.match(r"([A-Z][^\d]+?) ((?:[\d,.]{5,}\s*){7,9})$", line)
        if m:
            x = m[2].split()  # empty cells are always at the left
            rows += [(full.get(m[1], m[1]), y, round(float(v.replace(",", "")))) for y, v in zip(years[-len(x):], x)]
    return _long(rows)


def spain() -> pd.DataFrame:
    """1705 and 1752: Perez Garcia, tables 1B, 3B and 5B (estimates from baptisms).
    1787 and 1797: the census printed in 1801, copied by eye from the scan of the INE; it is in this repo."""
    region = {"Galicia": "Galicia", "Asturias": "Asturias", "Cantabria": "Old Castile & Leon", "(sin Álava)": "Basque Country & Navarre",
              "Cataluña": "Catalonia", "Valencia": "Valencia", "Andalucía Oriental": "Andalusia", "Murcia": "Murcia",
              "Baleares": "Balearic Islands", "Castilla-León": "Old Castile & Leon", "Castilla-La Mancha": "New Castile",
              "Extremadura": "Extremadura", "Andalucía Occiden.": "Andalusia", "Álava/Navarra": "Basque Country & Navarre", "Aragón": "Aragon"}
    rows = []
    for line in pdf_lines("perez_garcia", [11, 16, 20]):
        m = re.match(r"(\D+?) (\d{1,3}(?:\.\d{3})+)\** (\d{1,3}(?:\.\d{3})+)\** \+", line)
        if m and m[1] in region:
            rows += [(region[m[1]], y, int(v.replace(".", ""))) for y, v in ((1705, m[2]), (1752, m[3]))]
    c = pd.read_csv(data.DATA / "spain_census_1787_1797.csv").dropna(subset="region")
    for y in (1787, 1797):
        rows += list(zip(c.region, [y] * len(c), c[f"people_{y}"]))
    return _long(rows).groupby(["unit", "year"], as_index=False).people.sum()


def netherlands() -> pd.DataFrame:
    """1500 to 1849, ten provinces (Holland as one): Paping 2014, appendix C, cities plus countryside.

    Most values are calculated between two real estimates of different years (see his appendix B).
    1400 and 1450 are left out: some provinces are empty there. Numbers in brackets are rougher.
    """
    years, part, rows = (), "", []
    for line in pdf_lines("paping", [28, 29]):
        if line in ("Cities", "Countryside"):
            part = line
        elif re.fullmatch(r"\d{4}( \d{4}){4}", line):
            years = tuple(map(int, line.split()))
        elif m := re.match(r"([A-Z][A-Za-z-]+) (\(?\d[\d,.() ]*)$", line):
            x = [int(re.sub(r"\D", "", v)) for v in m[2].split()]
            unit = "Holland" if m[1] in ("North-Holland", "South-Holland") else m[1]
            rows += [(part, unit, y, v) for y, v in zip(years[-len(x):], x)]  # empty cells are always at the left
    d = pd.DataFrame(rows, columns=["part", "unit", "year", "people"])
    d = d.groupby(["unit", "year", "part"]).people.sum().unstack().dropna().sum(axis=1).reset_index(name="people")
    return d[d.year >= 1500].astype({"people": "int64"})


READ = {"England": england, "China": china, "China 1776-1851": china_qing, "France": france, "Italy": italy, "Spain": spain,
        "Netherlands": netherlands}


def main(countries: list[str]) -> int:
    for c in countries or [c for c, r in data.datasets().iterrows() if r.in_repo == "no"]:
        try:
            d = READ[c]()
        except ByHand as e:
            print(f"{c}: {e}")
            continue
        data.path(c).parent.mkdir(parents=True, exist_ok=True)
        d.to_csv(data.path(c), index=False)
        print(f"{c}: {d.unit.nunique()} units, years {sorted(d.year.unique().tolist())} -> {data.path(c)}")
    return check()


def check() -> int:
    """Every table against the total that is printed in its source."""
    bad = 0
    for r in pd.read_csv(data.DATA / "printed_totals.csv").itertuples():
        if not data.path(r.country).exists():
            continue
        s = data.counts(r.country)[r.year].sum()
        ok = abs(s - r.printed) <= r.allowed
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {r.country} {r.year}: sum {s:,.0f}, printed {r.printed:,.0f}")
    print("All tables add up." if not bad else f"{bad} tables do not add up.")
    return int(bad > 0)
