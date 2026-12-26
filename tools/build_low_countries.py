"""Makes data/brabant.csv and data/hainaut.csv from the digitised lists of '(Re)counting the Uncounted'.

You only need this to rebuild the two files. Download the ZIP of https://doi.org/10.34894/V06QW8 in a browser
(the site keeps programs out) and run: python tools/build_low_countries.py doi-10.34894-v06qw8.zip

Brabant: six counts of all households. The villages are summed per district, because later lists split them differently.
Hainaut: four counts of all households, place by place. The lists of 1406 and 1424 hold taxed households only and are not used.
"""
import difflib
import io
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
Z = zipfile.ZipFile(sys.argv[1])


def read(name: str) -> pd.DataFrame:
    d = pd.read_csv(io.BytesIO(Z.read(f"census_{name}.tsv")), sep="\t", dtype=str, quoting=3, keep_default_na=False, encoding="utf-8-sig")
    d["people"] = pd.to_numeric(d.PRIMARY_UNIT, errors="coerce")
    return d[d.people.notna()].assign(year=int(name[2:6]))


def plain(s: str) -> str:
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())


def brabant() -> pd.DataFrame:
    d = pd.concat(read(f"BR{y}a") for y in (1437, 1464, 1472, 1480, 1496, 1526))
    d = d[d.ADM4 != "Megen"]  # its own lordship, only in the first list
    return d.groupby([d.ADM4.rename("unit"), d.ADM3.rename("region"), "year"]).people.sum().reset_index()


def hainaut() -> pd.DataFrame:
    d = pd.concat(read(f"HA{y}a") for y in (1444, 1458, 1531, 1540))
    d = d[d.IDENTIFIER_SRC != ""]
    g = d.groupby(["IDENTIFIER_SRC", "year"])
    n, name = g.people.sum().unstack(), g.LOCALITIES.apply(lambda x: " + ".join(sorted(x))).unstack()
    region = d[d.year == 1458].drop_duplicates("IDENTIFIER_SRC").set_index("IDENTIFIER_SRC").ADM2
    n = n.dropna()
    n = n[(n > 0).all(axis=1)]
    first = name[1458]
    # the same number can stand for two places in the print: keep a place only if its name stays the same
    same = [i for i in n.index if all(difflib.SequenceMatcher(None, plain(first[i]), plain(x)).ratio() > 0.6 for x in name.loc[i])]
    n = n.loc[same]
    u = first[same]
    u = u.where(~u.duplicated(keep=False), u + " (" + region[same] + ")")
    u = u.where(~u.duplicated(keep=False), u + " " + u.index)
    n = n.assign(unit=u, region=region[same]).melt(["unit", "region"], var_name="year", value_name="people")
    return n.sort_values(["unit", "year"])


units = pd.read_csv(DATA / "units.csv")
units["area_km2"] = units.area_km2.astype("Int64")
units = units[~units.country.isin(["Brabant", "Hainaut"])]
for country, d in (("Brabant", brabant()), ("Hainaut", hainaut())):
    assert not d.duplicated(["unit", "year"]).any() and d.groupby("unit").region.nunique().max() == 1
    d["people"] = d.people.round().astype(int)
    d[["unit", "year", "people"]].to_csv(DATA / f"{country.lower()}.csv", index=False)
    u = d.drop_duplicates("unit").sort_values(["region", "unit"])
    units = pd.concat([units, pd.DataFrame({"country": country, "unit": u.unit, "region": u.region})])
    print(country, len(u), "units,", u.region.nunique(), "regions,", d.groupby("year").people.sum().to_dict())
units.to_csv(DATA / "units.csv", index=False)
