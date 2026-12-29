"""France around 1700: divides the provinces of Vauban's count with the hearths of their tax districts.

    python open_map/how_it_was_made/france_1700.py          writes the count of 1700 into counts.csv, places.csv and sources.csv
    python open_map/how_it_was_made/france_1700.py show     prints the people of every province, by region of today

Vauban gives 28 provinces, most of them as large as five regions of today. Three tables help to divide them:
- france_1700.csv: Vauban's numbers beside those of the reports he used, as Levasseur printed them in 1889 (page 204).
- france_hearths.csv: hearths of 443 tax districts (Doisy 1753). Their totals are almost the same as in a list of 1720 (Levasseur 1889, pages 208 and 209), so the hearths are of about 1720 or a little before. "regions" says how a district is divided: by its parishes, or as a whole to one region.
- france_parishes.csv: 20,977 parishes of a dictionary of 1726 that we found on a map of today. They only say in which regions a district lay. Its numbers were not counted the same way everywhere, so they stand for people inside one district only.

People of a district = people of the province x hearths of the district / hearths of all its districts. The province keeps its number, so the hearths need not be people.
Where a "hearth" was only a share of the tax (Provence, Dauphiné, Montauban, Béarn, Brittany), where the numbers look like people (Artois), or where all lies in one region or the borders are unsure (Flanders, Roussillon, Three Bishoprics), the province stays whole."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
MAP = HERE.parent
COUNT = "1700"

BY_HEARTHS = "divided with the hearths of the tax districts in Doisy, Le royaume de France et les états de Lorraine, Paris 1753, pages 9 to 72 (https://archive.org/details/bub_gb_3KqcNV8zsykC), and the parishes of the Dictionnaire universel de la France, Paris 1726, placed with GeoNames (CC BY 4.0)"
REPORTS = "Reports of 1696 to 1699, as printed by E. Levasseur, La population française, volume 1, Paris 1889, pages 204 to 206"
SOURCES = {
    "vauban_doisy": (f"S. de Vauban, La dixme royale, 1707, chapter 7: people of the province, {BY_HEARTHS}", "http://echo.auxerre.free.fr/dossier_telechargement/Vauban/La%20dixme%20royale.pdf", "public domain"),
    "levasseur": (REPORTS, "https://archive.org/details/lapopulationfran01leva", "public domain"),
    "levasseur_doisy": (f"{REPORTS}: people of the province, {BY_HEARTHS}", "https://archive.org/details/lapopulationfran01leva", "public domain"),
    "doisy": ("Doisy, Le royaume de France et les états de Lorraine, Paris 1753, pages 42 to 44: hearths x 4; places with the parishes of the Dictionnaire universel de la France, Paris 1726, and GeoNames (CC BY 4.0)", "https://archive.org/details/bub_gb_3KqcNV8zsykC", "public domain"),
}
PER_HEARTH = 4   # what Vauban himself takes for Tours, Riom, Caen and Rouen (Levasseur, notes 12, 14, 17 and 18)
# Vauban's number is changed only where two things speak against it by more than a quarter: the hearths of Doisy x 4, and the report he used, or what Des Cilleuls says about it.
# False takes the three corrections back: then run this script, rebuild --save and france_hungary_tests.py again
CORRECT = False
ADDED = {"Berry": (201232, "people, as in the report; not in Vauban", "levasseur")}
CORRECTED = {
    "Soissons": (322500, "people, as in the report that Vauban used", "levasseur"),
    "Flanders and Hainaut": (160937 + 158836 + 85449, "people; Walloon Flanders as in the report that Vauban used", "levasseur"),
    "Burgundy with Bresse": (PER_HEARTH * 150203, "people, worked out from hearths", "doisy"),
}
WHOLE = {"Paris (city)": "Paris", "Brittany": "Côtes-d'Armor, Finistère, Ille-et-Vilaine, Morbihan, Loire-Atlantique", "Provence": "Bouches-du-Rhône, Var, Alpes-de-Haute-Provence, Alpes-Maritimes, Vaucluse",
         "Dauphine": "Isère, Drôme, Hautes-Alpes", "Montauban": "Lot, Aveyron, Tarn-et-Garonne, Gers, Ariège, Haute-Garonne, Hautes-Pyrénées, Tarn", "Bearn": "Pyrénées-Atlantiques", "Flanders and Hainaut": "Nord", "Artois": "Pas-de-Calais", "Roussillon": "Pyrénées-Orientales",
         "Three Bishoprics": "Moselle, Meuse, Meurthe-et-Moselle"}
INSIDE = {"Moselle": .4, "Meuse": .45, "Meurthe-et-Moselle": .1, "Alpes-Maritimes": .4, "Vaucluse": .2}   # how much of a region was French in 1700, set by hand as before
OUTSIDE = {"Savoie", "Haute-Savoie", "Vosges", "outside"}
SMALL, SMALL_HERE = .005, .04   # a piece with less than this part of its province, or of its region, is dropped: most are parishes placed at a wrong village of the same name


def provinces(correct: bool = CORRECT) -> dict[str, tuple[int, str, str]]:
    """People of every province, what was counted, and the source."""
    t = pd.read_csv(HERE / "france_1700.csv", dtype=str, keep_default_na=False)
    changed = ADDED | (CORRECTED if correct else {})
    return {r.province: changed.get(r.province) or (int(r.vauban), "people", "vauban") for r in t.itertuples()}


def pieces(correct: bool = CORRECT) -> pd.DataFrame:
    """People of every province by region of today."""
    people = {u: x[0] for u, x in provinces(correct).items()}
    h = pd.read_csv(HERE / "france_hearths.csv", dtype=str, keep_default_na=False)
    h = h[(h.role == "unit") & (h.regions != "")]
    h = h.assign(hearths=h.hearths.astype(float), district=h.generality + ": " + h.unit.replace("Haut Vivarais", "Viviers"))
    p = pd.read_csv(HERE / "france_parishes.csv", keep_default_na=False)
    rows = []
    for (province, district, how), g in h.groupby(["province_1700", "district", "regions"], sort=False):
        n = g.hearths.sum()
        if how != "parishes":
            rows.append((province, how, n))
            continue
        s = p[p.district == district].groupby("region").people_1726.sum()
        rows += [(province, r, n * x) for r, x in (s / s.sum()).items()]
        if district.startswith("Amiens"):   # Boulogne and Calais paid other taxes and are missing in Doisy: as many people beside the six districts as in the dictionary
            six, more = p[p.district.str.startswith("Amiens") & (p.district != "Amiens: Boulogne and Calais")].people_1726.sum(), p[p.district == "Amiens: Boulogne and Calais"].people_1726.sum()
            rows.append((province, "Pas-de-Calais", n * more / six))
    d = pd.DataFrame(rows, columns=["province", "region", "x"]).groupby(["province", "region"], as_index=False).x.sum()
    for province, regions in WHOLE.items():   # not divided: the parishes only say how much of a region belongs to it
        s = p[(p.province_1700 == province) & p.region.isin(regions.split(", "))].groupby("region").people_1726.sum()
        s = s if len(s) else pd.Series(1., index=regions.split(", "))
        d = pd.concat([d, pd.DataFrame(dict(province=province, region=s.index, x=s.values))])
    d["people"] = d.x / d.groupby("province").x.transform("sum") * d.province.map(people)
    small = (d.people < SMALL * d.province.map(people)) | (d.people < SMALL_HERE * d.groupby("region").people.transform("sum")) | d.region.isin(OUTSIDE - {"outside"})
    d = d[~small]
    d["people"] *= d.province.map(people) / d.groupby("province").people.transform("sum")
    d = d[d.region != "outside"]   # seven districts of Alsace that are German today
    d["part"] = d.people / d.groupby("region").people.transform("sum") * d.region.map(INSIDE).fillna(1)
    return d.drop(columns="x").sort_values(["province", "people"], ascending=[True, False]).reset_index(drop=True)


def tables(correct: bool = CORRECT) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The rows of counts.csv and places.csv."""
    d = pieces(correct)
    counts, places = [], []
    for u, (n, what, source) in provinces(correct).items():
        g = d[d.province == u]
        if u in WHOLE:
            counts.append(("France", COUNT, 1700, u, float(n), what, "count", source))
            places += [("France", COUNT, u, f"FRA:{r.region}", round(r.part, 3)) for r in g.itertuples()]
            continue
        for r in g.itertuples():
            counts.append(("France", COUNT, 1700, f"{u}, in {r.region}", round(r.people, 1), what + ", province divided by hearths", "estimate" if source == "doisy" else "count", source if source == "doisy" else source + "_doisy"))
            places.append(("France", COUNT, f"{u}, in {r.region}", f"FRA:{r.region}", round(r.part, 3)))
    return (pd.DataFrame(counts, columns=["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]), pd.DataFrame(places, columns=["country", "count", "unit", "region_id", "part"]))


def write() -> None:
    for file, rows in zip(("counts.csv", "places.csv"), tables()):
        old = pd.read_csv(MAP / file)
        mine = (old.country == "France") & (old["count"] == COUNT)
        pd.concat([old[~mine], rows], ignore_index=True).to_csv(MAP / file, index=False)
        print(file, len(old), "->", len(old) - mine.sum() + len(rows), "rows")
    s = pd.read_csv(MAP / "sources.csv")
    used = set(pd.read_csv(MAP / "counts.csv").source_id)
    s = s[~s.source_id.isin(set(SOURCES) - used)].reset_index(drop=True)
    for k, x in SOURCES.items():
        if k not in used:
            continue
        if k in set(s.source_id):
            s.loc[s.source_id == k, ["source", "link", "licence"]] = x
        else:
            s.loc[len(s)] = [k, *x]
    s.to_csv(MAP / "sources.csv", index=False)


def show() -> None:
    d = pieces()
    for u, g in d.groupby("province", sort=False):
        print(f"{u} {g.people.sum():,.0f}:", ", ".join(f"{r.region} {r.people:,.0f} ({r.part:.2f})" for r in g.itertuples()))


if __name__ == "__main__":
    {"show": show}.get("".join(sys.argv[1:]), write)()
