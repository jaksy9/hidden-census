"""France around 1700: divides the provinces of Vauban's count with the hearths of their tax districts.

    python open_map/how_it_was_made/france_1700.py          writes the count of 1700 into counts.csv, places.csv and sources.csv
    python open_map/how_it_was_made/france_1700.py show     prints the people of every province by region of today, beside its hearths and the dictionary

Vauban gives 28 provinces, most of them as large as five regions of today. Three tables help to divide them:
- france_1700.csv: Vauban's numbers beside those of the reports he used, as Levasseur printed them in 1889 (page 204).
- france_hearths.csv: hearths of 443 tax districts (Doisy 1753). Most of their totals by tax province are the same as in a list of 1720, or within about 5 % of it (Levasseur 1889, pages 208 and 209; not so Metz +31 %, Artois -16 %, Hainaut +15 %), so the hearths are of about 1720 or a little before. The large towns are in them (Lyon 7,780, Toulouse 8,265), only Orléans and Chartres have no number. "regions" says how a district is divided: by its parishes, or as a whole to one region.
- france_parishes.csv: 20,388 parishes and 337 towns (large ones and most chief towns of a district) of a dictionary of 1726 that we found on a map of today. Left out are numbers under 20, because nearly all of them have lost their first digits in the reading, and places far from their district (more than 50 km from its middle and more than 2.5 times as far as three quarters of its parishes), because most of them are another village of the same name. Of entries that stand twice only one is kept. They only say in which regions a district lay. Its numbers were not counted the same way everywhere, so they stand for people inside one district only.

People of a district = people of the province x hearths of the district / hearths of all its districts. The province keeps its number, so the hearths need not be people. Burgundy is left out, see LEFT_OUT.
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
    "vauban_doisy": (f"S. de Vauban, La dixme royale, 1707, chapter 7: people of the province, {BY_HEARTHS}", "http://echo.auxerre.free.fr/dossier_telechargement/Vauban/La%20dixme%20royale.pdf", "public domain; places from GeoNames, CC BY 4.0"),
    "levasseur": (REPORTS, "https://archive.org/details/lapopulationfran01leva", "public domain"),
    "levasseur_doisy": (f"{REPORTS}: people of the province, {BY_HEARTHS}", "https://archive.org/details/lapopulationfran01leva", "public domain; places from GeoNames, CC BY 4.0"),
    "doisy": ("Doisy, Le royaume de France et les états de Lorraine, Paris 1753, pages 42 to 44: hearths x 4; places with the parishes of the Dictionnaire universel de la France, Paris 1726, and GeoNames (CC BY 4.0)", "https://archive.org/details/bub_gb_3KqcNV8zsykC", "public domain; places from GeoNames, CC BY 4.0"),
}
PER_HEARTH = 4   # what Vauban himself takes for Tours, Riom, Caen and Rouen (Levasseur, notes 12, 14, 17 and 18)
# Vauban's number is changed where it is more than a quarter above the hearths of Doisy x 4, and where the report he used has a much lower number (Soissons, Walloon Flanders). Limoges is as far above, but its report has 130,000 hearths.
# Flanders: this number is only roughly right. The reports count the land that France held before 1713, with Ypres and Furnes in Flemish Flanders, and Mons and Ath in the 201,012 people of Hainaut (Boulainvilliers 1752, volume 4, pages 511 to 527 and 660 to 662). We take the first as it is, and for Hainaut Vauban's 85,449, which seems exact to Des Cilleuls (note 25). So 55,000 to 70,000 of these people lived in Belgium of today. The 91,500 hearths of Doisy, nearly all in France of today, times 4 to 4.5 give 366,000 to 412,000, but Levasseur finds such a list too low for Hainaut (page 213, note 2).
# Burgundy: no number holds. Vauban's 1,266,359 seems to be worked out from the salt that was used, at a rate that Des Cilleuls calls much exaggerated (note 29). Later numbers are lower, 1,043,375 in Expilly and 1,105,408 in the census of 1786, the best of that time (Levasseur, pages 219 and 220). Hearths x 4 (600,812) are too low: Levasseur says that such a list also fits Burgundy badly, though to a lesser degree (page 213, note 2), and the report has 90,000 people for the Mâconnais, 6.8 to a hearth of Doisy (Boulainvilliers, volume 4, page 192). So the province is left out, and the map fills it from its neighbours and from the years around.
# To choose otherwise, change these two lines (a single name needs a comma: ("Soissons",)): a name in CORRECT gets the number of CORRECTED, a name in LEFT_OUT none, any other Vauban's. Then run this script, rebuild --save and france_hungary_tests.py, and correct the numbers in the texts.
CORRECT = ("Soissons", "Flanders and Hainaut")
LEFT_OUT = ("Burgundy with Bresse",)
ADDED = {"Berry": (201232, "people, as in the report; not in Vauban", "levasseur")}   # only 2.9 people per hearth of Doisy, the lowest of all. Des Cilleuls thinks it likely that the report worked it out from its 66,475 hearths (note 7)
CORRECTED = {
    "Soissons": (322500, "people, as in the report that Vauban used", "levasseur"),
    "Flanders and Hainaut": (160937 + 158836 + 85449, "people; Walloon Flanders as in the report that Vauban used", "levasseur"),
    "Burgundy with Bresse": (PER_HEARTH * 150203, "people, worked out from hearths", "doisy"),
}
FOR_BORDERS = {"Burgundy with Bresse": 90000 / 13183 * 150203}   # only to work out how much of a region lay in a province that is left out: people to a hearth as in the Mâconnais
WHOLE = {"Paris (city)": "Paris", "Brittany": "Côtes-d'Armor, Finistère, Ille-et-Vilaine, Morbihan, Loire-Atlantique", "Provence": "Bouches-du-Rhône, Var, Alpes-de-Haute-Provence, Alpes-Maritimes, Vaucluse",
         "Dauphine": "Isère, Drôme, Hautes-Alpes", "Montauban": "Lot, Aveyron, Tarn-et-Garonne, Gers, Ariège, Haute-Garonne, Hautes-Pyrénées, Tarn", "Bearn": "Pyrénées-Atlantiques", "Flanders and Hainaut": "Nord", "Artois": "Pas-de-Calais", "Roussillon": "Pyrénées-Orientales",
         "Three Bishoprics": "Moselle, Meuse, Meurthe-et-Moselle"}
INSIDE = {"Moselle": .4, "Meuse": .45, "Meurthe-et-Moselle": .1, "Alpes-Maritimes": .4, "Vaucluse": .2}   # how much of a region was French in 1700, set by hand as before
OUTSIDE = {"Savoie", "Haute-Savoie", "Vosges", "outside"}
SMALL, SMALL_HERE = .005, .04   # a piece with less than this part of its province, or of its region, is dropped: most are parishes placed at a wrong village of the same name


def provinces(correct: tuple = CORRECT, left_out: tuple = LEFT_OUT) -> dict[str, tuple[int, str, str]]:
    """People of every province that is not left out, what was counted, and the source."""
    t = pd.read_csv(HERE / "france_1700.csv", dtype=str, keep_default_na=False)
    changed = ADDED | {u: CORRECTED[u] for u in correct}
    return {r.province: changed.get(r.province) or (int(r.vauban), "people", "vauban") for r in t.itertuples() if r.province not in left_out}


def districts() -> tuple[pd.DataFrame, pd.DataFrame]:
    """The hearths of the districts, and the parishes with the people that each stands for."""
    h = pd.read_csv(HERE / "france_hearths.csv", dtype=str, keep_default_na=False)
    h = h[(h.role == "unit") & (h.regions != "")]
    h = h.assign(hearths=h.hearths.astype(float), parishes=pd.to_numeric(h.parishes, errors="coerce"), district=h.generality + ": " + h.unit.replace("Haut Vivarais", "Viviers"))
    p = pd.read_csv(HERE / "france_parishes.csv", keep_default_na=False)
    # Nearly all large towns are in the list (not Aix, Agen and Niort, for which we found no number), but only a little more than half of the parishes: so these count for the missing ones too
    town, printed, found = p.kind == "town", h.groupby("district").parishes.sum(), p[p.kind == "parish"].groupby("district").size()
    known = printed[printed > 0].index.intersection(found.index)
    usual = printed[known].sum() / found[known].sum()
    each = ((printed[known] - p[town].groupby("district").size().reindex(known, fill_value=0)) / found[known]).clip(lower=1)
    p["people"] = p.people_1726 * p.district.map(each).fillna(usual).where(~town, 1)
    return h, p


def pieces(correct: tuple = CORRECT, left_out: tuple = LEFT_OUT) -> pd.DataFrame:
    """People of every province by region of today. A province that is left out is here too, with its number of FOR_BORDERS."""
    people = {u: x[0] for u, x in provinces(correct, left_out).items()} | {u: FOR_BORDERS[u] for u in left_out}
    h, p = districts()
    rows = []
    for (province, district, how), g in h.groupby(["province_1700", "district", "regions"], sort=False):
        n = g.hearths.sum()
        if how != "parishes":
            rows.append((province, how, n))
            continue
        s = p[p.district == district].groupby("region").people.sum()
        rows += [(province, r, n * x) for r, x in (s / s.sum()).items()]
        if district.startswith("Amiens"):   # Boulogne and Calais paid other taxes and are missing in Doisy: as many people beside the six districts as in the dictionary
            six, more = p[p.district.str.startswith("Amiens") & (p.district != "Amiens: Boulogne and Calais")].people.sum(), p[p.district == "Amiens: Boulogne and Calais"].people.sum()
            rows.append((province, "Pas-de-Calais", n * more / six))
    d = pd.DataFrame(rows, columns=["province", "region", "x"]).groupby(["province", "region"], as_index=False).x.sum()
    for province, regions in WHOLE.items():   # not divided: the parishes only say how much of a region belongs to it
        s = p[(p.province_1700 == province) & p.region.isin(regions.split(", "))].groupby("region").people.sum()
        s = s if len(s) else pd.Series(1., index=regions.split(", "))
        d = pd.concat([d, pd.DataFrame(dict(province=province, region=s.index, x=s.values))])
    d["people"] = d.x / d.groupby("province").x.transform("sum") * d.province.map(people)
    small = (d.people < SMALL * d.province.map(people)) | (d.people < SMALL_HERE * d.groupby("region").people.transform("sum")) | d.region.isin(OUTSIDE - {"outside"})
    d = d[~small]
    d["people"] *= d.province.map(people) / d.groupby("province").people.transform("sum")
    d = d[d.region != "outside"]   # seven districts of Alsace that are German today
    d["part"] = d.people / d.groupby("region").people.transform("sum") * d.region.map(INSIDE).fillna(1)
    return d.drop(columns="x").sort_values(["province", "people"], ascending=[True, False]).reset_index(drop=True)


def tables(correct: tuple = CORRECT, left_out: tuple = LEFT_OUT) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The rows of counts.csv and places.csv."""
    d = pieces(correct, left_out)
    counts, places = [], []
    for u, (n, what, source) in provinces(correct, left_out).items():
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
    d, (h, p) = pieces(), districts()
    hearths, book = h.groupby("province_1700").hearths.sum(), p.groupby("province_1700").people.sum()
    e = pd.read_csv(MAP / "estimates.csv").query("country == 'France'").pivot(index="region", columns="year", values="people")
    # how much of a region belongs to a province depends on the number itself, so once with our numbers and once with Vauban's
    # The map has more people in 1700 than the count (France as a whole comes from another source), so its people are brought to the scale of the count
    counted = ~d.province.isin(LEFT_OUT)
    scale = d.people[counted].sum() / (d.part * d.region.map(e[1700]))[counted].sum()
    back, vauban = ((x.part * x.region.map(e[1800])).groupby(x.province).sum() * e[1700].sum() / e[1800].sum() * scale for x in (d, pieces((), ())))
    now = (d.part * d.region.map(e[1700])).groupby(d.province).sum() * scale
    n = lambda s, u: f"{s[u]:,.0f}" if u in s.index else "none"
    for u, g in d.groupby("province", sort=False):
        print(f"{u}{', left out, the map gives it ' + n(now, u) + ', for the borders we take' if u in LEFT_OUT else ''} {g.people.sum():,.0f} (hearths x 4: {n(4 * hearths, u)}; dictionary of 1726, with the missing parishes like the others: {n(book, u)}; people of 1800 on the map if all of France had grown alike: {n(back, u)}, with Vauban's numbers {n(vauban, u)}):", ", ".join(f"{r.region} {r.people:,.0f} ({r.part:.2f})" for r in g.itertuples()))


if __name__ == "__main__":
    {"show": show}.get("".join(sys.argv[1:]), write)()
