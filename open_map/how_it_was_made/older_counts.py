"""Older counts for Italy, Austria and Switzerland: puts the numbers of older_counts.csv on the map.

    python open_map/how_it_was_made/older_counts.py          writes counts.csv, places.csv, printed_counts.csv and sources.csv
    python -m hidden_census rebuild --save                   works out the map again
    python open_map/how_it_was_made/older_counts.py tests    hides the counts again and writes tests.csv
    python open_map/how_it_was_made/older_counts.py before   the same hidden counts with the map before and after, in older_counts_tests.csv

It takes its own rows out first, so it can run again at any time, also after a merge.
older_counts.csv holds the numbers that we copied, as printed. "count", "year" and "unit_on_map" say where it goes; empty means that it is not used, and "remark" says why.
PLACES says which regions of today lie in an old unit, and which part of their people (1 if nothing is said). The parts follow the counts of 1763 to 1817, and in the Kingdom of Naples the towns of 1561 (naples_parts.py), never a test. Where no book gives a number, they are set by hand, the same as in the count of 1800 (such as Rieti .4)."""
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
MAP = HERE.parent

SOURCES = {
    "mazzella": ("S. Mazzella, Descrittione del Regno di Napoli, 1601, page 324, and the towns of every province on pages 35 to 317; he gives no year, 1561 is from Beloch 1888, pages 9, 12 and 13", "https://archive.org/details/bub_gb_GeNosdvCoM0C", "public domain"),
    "giustiniani": ("L. Giustiniani, Dizionario geografico-ragionato del Regno di Napoli, Naples 1797 to 1805, volumes 2 to 10 (the link is volume 8, the others stand in docs/sources.csv); only for the places of the old provinces of Naples: three towns whose page is missing in the scan of Mazzella (volumes 8, 9 and 10), Matera (volume 5, page 409) and the places of some other towns", "https://archive.org/details/bub_gb_Scs4Fmo886YC", "public domain"),
    "beloch": ("K. J. Beloch, La popolazione d'Italia nei secoli XVI, XVII e XVIII, Bulletin de l'Institut international de statistique 3, 1888, pages 1 to 42", "https://archive.org/details/bulletindelinst01unkngoog", "public domain"),
    "goehlert": ("V. Goehlert, Die Ergebnisse der in Oesterreich im vorigen Jahrhundert ausgeführten Volkszählungen, Sitzungsberichte der Akademie der Wissenschaften, phil.-hist. Classe 14, Vienna 1854, pages 64 to 67", "https://archive.org/details/SitzungsberichteOsterreichischeAkademiePHC14", "public domain"),
    "schuler": ("M. Schuler, Volkszählungen in der Schweiz vor 1850, Bundesamt für Statistik, Neuchâtel 2023, pages 100 to 341", "https://statistik.admin.ch/de/asset/25105964", "free reuse if the source is named (OPEN-BY, on its web page). The imprint of the book says non-commercial use only; asked about this, the office wrote to jaksy9 on 29 December 2026 that data marked OPEN-BY may be used freely"),
}

NAPLES = """Principato Citra: Salerno, Avellino .06, Potenza .06, Napoli .03
Principato Ultra: Avellino .87, Benevento .52, Foggia .04
Basilicata: Potenza .94, Matera .83, Barletta-Andria-Trani .04, Cosenza .02
Calabria Citra: Cosenza .98, Crotone .41, Catanzaro .11
Calabria Ultra: Reggio Calabria, Vibo Valentia, Catanzaro .89, Crotone .59
Terra d'Otranto: Lecce, Taranto, Brindisi .89, Matera .17
Terra di Bari: Bari, Barletta-Andria-Trani .96, Brindisi .11
Capitanata: Foggia .96, Campobasso .36, Benevento .13
Abruzzo Citra: Chieti, Pescara .3, L'Aquila .2, Isernia .17
Abruzzo Ultra: Teramo, L'Aquila .8, Pescara .7, Rieti .4
Abruzzo: Chieti, Teramo, L'Aquila, Pescara, Rieti .4, Isernia .17
Molise: Campobasso .64, Isernia .6, Benevento .06
Terra di Lavoro with Naples and its villages: Caserta, Napoli .97, Frosinone .4, Latina .35, Isernia .23, Benevento .18, Avellino .07"""   # worked out by naples_parts.py from the towns that Mazzella lists for 1561. The town of Benevento was the Pope's: 20,184 people in 1816 (Hassel 1824, page 197), 11 % of the province

LAZIO = "Roma, Viterbo, Frosinone .6, Latina .65, Rieti .6"
PAPAL = f"""Rome and Lazio: {LAZIO}
Umbria e Camerino: Perugia .95, Terni, Macerata .14
Marca: Ancona .9, Macerata .86, Fermo, Ascoli Piceno
Stato d'Urbino: Pesaro e Urbino, Ancona .1, Perugia .05
Umbria, the Marches and Urbino: Perugia, Terni, Ancona, Macerata, Fermo, Ascoli Piceno, Pesaro e Urbino
Romagna: Ravenna .85, Forlì-Cesena, Rimini
Ducato di Ferrara: Ferrara, Ravenna .15, Rovigo .37
Romagna and Ferrara: Ravenna, Forlì-Cesena, Rimini, Ferrara, Rovigo .37
Bologna: Bologna"""   # Ferrara north of the Po is in the province of Rovigo today; Camerino held 14 % of Macerata in 1816

VENICE = """Friuli: Udine, Pordenone
Treviso, Venice and the Dogado: Treviso, Venezia, Rovigo .08
Padua: Padova
Vicenza: Vicenza
Verona: Verona
Belluno, Feltre and Cadore: Belluno
Rovigo: Rovigo .55
Brescia: Brescia
Bergamo: Bergamo .85
Crema: Cremona .2"""   # the Gera d'Adda, a part of today's Bergamo, was Milanese (.15 is set by hand). Of the province of Rovigo, Venice had 64,167 people in 1766 and the Dogado Adria with 9,504 (Beloch, pages 26 and 27), 55 and 8 % after the count of 1800; the rest was the Pope's

MILAN = """Milan and Como: Milano, Monza e Brianza, Varese, Como, Lecco, Bergamo .15
Pavia: Pavia
Cremona: Cremona .8
Lodi: Lodi
Novara: Novara .8
Tortona and Alessandria: Alessandria .305
Tortona: Alessandria .11"""   # today's province of Alessandria: Alessandria 70,728, Tortona 39,993, Acqui 91,535 and Casale 94,370 people in 1789, and Novi in the duchy of Genoa 66,479 in 1802 (Hassel 1824, pages 190 and 193; Beloch, pages 36 and 37)

SOUTH = {}   # the whole kingdom as one unit: the parts of each region added up, with Abruzzo once
for line in NAPLES.splitlines():
    if not line.startswith(("Abruzzo Citra", "Abruzzo Ultra")):
        for x in line.split(": ")[1].split(", "):
            m = re.fullmatch(r"(.*?)(?: (\.\d+))?", x)
            SOUTH[m[1]] = SOUTH.get(m[1], 0) + float(m[2] or 1)
SOUTH = ", ".join(r + (f" {x:.2f}".replace(" 0.", " .") if x < .999 else "") for r, x in SOUTH.items())
STATES = f"""Sicily: Agrigento, Caltanissetta, Catania, Enna, Messina, Palermo, Ragusa, Siracusa, Trapani
Kingdom of Naples: {SOUTH}
Papal States: {LAZIO}, Perugia, Terni, Ancona, Macerata, Fermo, Ascoli Piceno, Pesaro e Urbino, Ravenna, Forlì-Cesena, Rimini, Ferrara, Bologna, Rovigo .37
Tuscany and Lucca: Firenze, Prato, Pistoia, Arezzo, Pisa, Livorno, Siena, Grosseto, Lucca, Massa-Carrara
Tuscany: Firenze, Prato, Pistoia, Arezzo, Pisa, Livorno, Siena, Grosseto, Massa-Carrara .5
Lucca: Lucca .93
Republic of Venice: Udine, Pordenone, Treviso, Venezia, Padova, Vicenza, Verona, Belluno, Rovigo .63, Brescia, Bergamo .85, Cremona .2
State of Milan: Milano, Monza e Brianza, Varese, Como, Lecco, Lodi, Pavia, Novara, Verbano-Cusio-Ossola, Cremona .8, Bergamo .15, Alessandria .305, Vercelli .27
Piedmont: Torino, Cuneo, Asti, Aosta, Biella, Vercelli .73, Alessandria .512
Mantua: Mantova
Genoa: Genova, Savona, Imperia, La Spezia, Alessandria .183
Sardinia: Cagliari, Carbonia-Iglesias, Medio Campidano, Nuoro, Ogliastra, Olbia-Tempio, Oristrano, Sassari"""
# "Tuscany and Lucca" is the whole region of today (Beloch, page 21). The Grand Duchy alone had the Lunigiana, but not Massa. The Garfagnana, 7 % of the province of Lucca, belonged to Modena (Hassel 1824, pages 200 to 202). Pietrasanta and Barga, also in the province of Lucca, were Tuscan (pages 198 and 201), but we found no number for them, so they stay with Lucca, as in the count of 1800
# The Valsesia (Varallo, 27 % of the province of Vercelli in 1789) was Milanese until 1707 (Hassel 1823, page 6; 1824, page 190). Beloch does not say if his "Novarese" of 1542 holds it, so it is in no unit of that year
# Savoy got the Lomellina in 1707 too, but Beloch counts it to the State of Milan in 1715 (53,874 people, page 29), so Pavia stays whole there

AUSTRIA = """Niederösterreich: Niederösterreich
Oberösterreich: Oberösterreich
Steiermark: Steiermark
Kärnten: Kärnten"""

# Every unit is a canton in the borders that the book calls those of today (since 1996). Bern is one unit: the old canton, the Bernese Jura and Biel, which stand in two tables of the book
# The cantons did not count in the same year. Four years stand for the counts around them: 1749, 1768 and 1798 are the years of large counts, and from 1678 the counts of 1667 to 1692 are at most 14 years away
# The rule, set before the first test: from each canton the count closest to that year and at most 15 years from it, of the whole canton, with at most a fifth of the people estimated, and three cantons at least
# Made clearer after the first test: each count stands for one year only (Bern and Vaud counted in 1764, 15 years from 1749), and "estimated" means by any later historian, not only by the author
# Taken off after the first test, because of the pages around the tables: Fribourg 1669, Ticino 1683, Basel-Stadt 1743 and Glarus 1777
CANTONS = "\n".join(f"{x}: {x}" for x in ("Zürich", "Bern", "Luzern", "Uri", "Schwyz", "Obwalden", "Nidwalden", "Glarus", "Zug", "Fribourg", "Solothurn", "Basel-Stadt", "Basel-Landschaft", "Schaffhausen", "Appenzell Ausserrhoden",
                                           "Appenzell Innerrhoden", "St. Gallen", "Graubünden", "Aargau", "Thurgau", "Ticino", "Vaud", "Valais", "Neuchâtel", "Genève", "Jura"))

# count without its year: (prefix of the region ids, country, places)
PLACES = {
    "provinces of Naples": ("ITA", "Italy", NAPLES),
    "Papal provinces": ("ITA", "Italy", PAPAL),
    "Venetian provinces": ("ITA", "Italy", VENICE),
    "State of Milan": ("ITA", "Italy", MILAN),
    "Tuscany and Lucca": ("ITA", "Italy", STATES),
    "Italian states": ("ITA", "Italy", STATES),
    "lands": ("AUT", "Austria", AUSTRIA),
    "Swiss cantons": ("CHE", "Switzerland", CANTONS),
}
# parts that differ in one year, because something is missing in the count: (count, unit, region): part
OTHER_PARTS = {
    **{(f"provinces of Naples {y}", *k): v for y in (1669, 1788) for k, v in {("Terra d'Otranto", "Matera"): 0, ("Basilicata", "Matera"): 1}.items()},   # the town of Matera, in Terra d'Otranto in every earlier list, stands under Basilicata in 1669 (Giustiniani 1802, volume 5, page 409)
    ("Italian states 1715", "State of Milan", "Alessandria"): .11,   # Alessandria was in Piedmont by then, Tortona not yet (Beloch, page 33)
    ("Italian states 1715", "Piedmont", "Alessandria"): .707,   # all but Tortona and Novi
    ("Italian states 1715", "State of Milan", "Vercelli"): 0,
    ("Italian states 1715", "Piedmont", "Vercelli"): 1,
    ("Venetian provinces 1548", "Belluno, Feltre and Cadore", "Belluno"): .77,   # no Cadore; these four after the numbers of 1766
    ("Venetian provinces 1620", "Friuli", "Udine"): .99,   # no Palma
    ("Venetian provinces 1620", "Vicenza", "Vicenza"): .90,   # no Bassano
    ("Venetian provinces 1620", "Verona", "Verona"): .94,   # no Peschiera and Cologna
    **{("State of Milan 1725", "Milan and Como", x): .80 for x in ("Milano", "Monza e Brianza", "Varese", "Como", "Lecco")},   # no cities of Milan, Como, Pavia and Cremona; these after the numbers of 1763
    ("State of Milan 1725", "Milan and Como", "Bergamo"): .12,
    ("State of Milan 1725", "Pavia", "Pavia"): .18,   # without the city, and only the land north of the Po, as in 1763
    ("State of Milan 1725", "Cremona", "Cremona"): .67,
    **{(f"State of Milan {y}", "Pavia", "Pavia"): .27 for y in (1763, 1773)},   # only the part that stayed Milanese in 1748, after the numbers of 1800 (Beloch) and 1817 (Hassel)
    **{(f"Swiss cantons {y}", "Zürich", "Zürich"): .99 for y in (1678, 1768)},   # no Dietikon and Rheinau: 1,317 of 182,290 people in 1799 (Schuler, pages 100 to 104)
    ("Swiss cantons 1768", "Bern", "Bern"): .97,   # no Schwarzenburg: 6,800 people beside 191,576 (Schuler, page 125)
}
# only a part of the old unit lies in today's country: unit: (factor, how it is written)
ONLY_A_PART = {"Steiermark": ((286442 + 62538 + 87388) / 766261, " * (286442 + 62538 + 87388) / 766261")}   # districts of Graz, Bruck and Judenburg among all five in 1816 (Hassel); the others are in Slovenia
# not in tests.csv: we changed the places of this count after we had seen its own test (three ceded districts that do not fit, see older_counts.csv)
NOT_TESTED = {("Italy", 1725)}
KIND = {"hearths": "tax list", "people, estimated by Beloch from counts": "estimate"}


def number(printed: str) -> float:
    m = re.fullmatch(r"(\d+)(?: (\d)/(\d))?", printed)
    return int(m[1]) + (int(m[2]) / int(m[3]) if m[2] else 0)


def tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """The rows of counts.csv, places.csv and printed_counts.csv that come from older_counts.csv."""
    d = pd.read_csv(HERE / "older_counts.csv", dtype=str, keep_default_na=False)
    counts, places, printed = [], [], []
    for (name, unit), g in d[d["count"] != ""].groupby(["count", "unit_on_map"], sort=False):
        year, (prefix, country, where) = int(g.year.iloc[0]), PLACES[re.sub(r" \d{4}$", "", name)]
        n, as_printed, what, source = sum(map(number, g.as_printed)), " + ".join(g.as_printed), " + ".join(g.counted.unique()), g.source_id.iloc[0]
        if country == "Austria" and unit in ONLY_A_PART:
            n, as_printed, what = n * ONLY_A_PART[unit][0], as_printed + ONLY_A_PART[unit][1], what + ", today's Austrian part after the districts of 1816"
        n = round(n, 1)
        counts.append((country, name, year, unit, n, what, KIND.get(what, "count"), source))
        printed.append((country, year, unit, as_printed, n, what, source))
        for r in dict(x.split(": ") for x in where.splitlines())[unit].split(", "):
            m = re.fullmatch(r"(.*?)(?: (\.\d+))?", r)
            part = OTHER_PARTS.get((name, unit, m[1]), float(m[2] or 1))
            if part:   # 0: not in this year
                places.append((country, name, unit, f"{prefix}:{m[1]}", part))
    return (pd.DataFrame(counts, columns=["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]), pd.DataFrame(places, columns=["country", "count", "unit", "region_id", "part"]),
            pd.DataFrame(printed, columns=["country", "year", "unit", "as_printed", "number", "counted", "source_id"]))


def write() -> None:
    new = tables()
    names = set(new[0]["count"])
    for file, rows in zip(("counts.csv", "places.csv", "printed_counts.csv"), new):
        old = pd.read_csv(MAP / file)
        mine = old["count"].isin(names) if "count" in old else old.source_id.isin(SOURCES)
        pd.concat([old[~mine], rows], ignore_index=True).to_csv(MAP / file, index=False)
        print(file, len(old), "->", len(old) - mine.sum() + len(rows), "rows")
    s = pd.read_csv(MAP / "sources.csv")
    for k, (source, link, licence) in SOURCES.items():
        if k in set(s.source_id):
            s.loc[s.source_id == k, ["source", "link", "licence"]] = source, link, licence
        else:
            s.loc[len(s)] = [k, source, link, licence]
    s.to_csv(MAP / "sources.csv", index=False)


def tests() -> None:
    """Hides every count again that can be hidden, and writes tests.csv. New are the counts of older_counts.csv: each hidden alone, and together with all counts of its country within 60 years."""
    from hidden_census import openmap
    t = pd.read_csv(MAP / "tests.csv", dtype={"also_hidden": str})
    years = {c: sorted(openmap.Country(c).shares) for c in {PLACES[re.sub(r" \d{4}$", "", n)][1] for n in set(tables()[0]["count"])}}
    rows = []
    for r in t.itertuples():
        if r.hidden_year in years.get(r.country, [r.hidden_year]) and (r.country, r.hidden_year) not in new_counts():
            rows.append((r.country, r.hidden_year, r.also_hidden if isinstance(r.also_hidden, str) else ""))
    for c, y in [n for n in new_counts() if n not in NOT_TESTED]:
        near = " ".join(str(z) for z in years[c] if z != y and abs(z - y) <= 60)
        rows += [(c, y, "")] + ([(c, y, near)] if near else [])
    out = []
    for c, y, also in rows:
        old = t[(t.country == c) & (t.hidden_year == y) & (t.also_hidden.fillna("") == also)]
        if len(old) and old.can_be_repeated.iloc[0].startswith("no"):
            out.append(tuple(old.iloc[0]))
            continue
        x = openmap.hide(c, y, [int(a) for a in also.split()])
        out.append((c, y, also, x["units"], x.get("years_to_closest_count"), x["our_rule"], x.get("straight_line"), x.get("closest_count_copied"), x["background_only"], x["HYDE"], "yes: python -m hidden_census hide"))
    new = pd.DataFrame(out, columns=t.columns)
    new.to_csv(MAP / "tests.csv", index=False)
    e = new.groupby(["country", "hidden_year"])[["our_rule", "straight_line", "closest_count_copied", "HYDE"]].mean()
    m = e.groupby("country").mean()
    print(f"{len(e)} counts of {len(m)} countries, mean of the countries:", m.mean().round(2).to_dict(), "closer than HYDE in", int((e.our_rule < e.HYDE).sum()))


def before() -> None:
    """Every hidden count of tests.csv with the map before these counts came and with the map now. A new count was not in the map before, so there the old map had to work it out without knowing it."""
    import numpy as np
    from hidden_census import openmap
    now, mine = openmap.table, tables()[0]
    c, p = now("counts"), now("places")
    first = "provinces of Naples 1561"   # was in the map before, as 1595
    drop = set(mine["count"]) - {first}
    old = {"counts": c[~c["count"].isin(drop)].assign(year=lambda d: d.year.where(d["count"] != first, 1595)), "places": p[~p["count"].isin(drop)]}
    t, new, rows = pd.read_csv(MAP / "tests.csv", dtype={"also_hidden": str}).fillna({"also_hidden": ""}), set(new_counts()) - {("Italy", 1561)}, []
    for r in t.itertuples():
        after, hyde, is_new = r.our_rule, r.HYDE, (r.country, r.hidden_year) in new
        held = np.nan
        if is_new and r.also_hidden:
            continue   # the old map knew none of the new counts, so one row is enough
        if r.can_be_repeated.startswith("no"):
            b = r.our_rule   # China, nothing changed
        elif is_new:
            full = openmap.Country(r.country)
            k = [a for a in full.counts if a[0] == r.hidden_year and any(set(a[1]) == set(g.unit) for _, g in mine[(mine.country == r.country) & (mine.year == r.hidden_year)].groupby("count"))]
            v, W = np.concatenate([a[2] for a in k]), np.vstack([a[3] for a in k])
            openmap.table = lambda n: old[n] if n in old else now(n)
            m = openmap.Country(r.country)
            openmap.table = now
            wrong = lambda e: round(float(50 * np.abs(v / v.sum() - e / e.sum()).sum()), 1)
            after = wrong(W @ np.exp(openmap.Country(r.country, hide=(r.hidden_year,)).log_shares(r.hidden_year)))   # on the new count alone, without others of the same year
            hyde = wrong(W @ openmap._ground()[1][openmap._nearest(r.hidden_year)].reindex(m.ids).fillna(0).values)
            e = W @ np.exp(m.log_shares(r.hidden_year))
            b = wrong(e)
            wide = np.array([m.together(r.hidden_year, [m.ids[j] for j in np.flatnonzero(w >= .5 * w.max())])[1] for w in W])
            held = round(100 * float(np.mean(np.abs(np.log(v / v.sum()) - np.log(e / e.sum())) <= wide)))
        else:
            y = 1595 if (r.country, r.hidden_year) == ("Italy", 1561) else r.hidden_year
            if y == 1595 and r.also_hidden:
                continue
            openmap.table = lambda n: old[n] if n in old else now(n)
            x = openmap.hide(r.country, y, [int(a) for a in r.also_hidden.split()])
            openmap.table = now
            b = x["our_rule"]
        rows.append((r.country, r.hidden_year, r.also_hidden, "new" if is_new else "in the map before", len(v) if is_new else r.units, b, after, hyde, held))
    d = pd.DataFrame(rows, columns=["country", "hidden_year", "also_hidden", "count", "units", "map_before", "map_now", "HYDE", "ranges_before_held_percent"])
    d.to_csv(HERE / "older_counts_tests.csv", index=False)
    print(d[(d.map_before != d.map_now) | (d["count"] == "new")].to_string(index=False))
    for k, g in d.groupby("count"):
        e = g.groupby(["country", "hidden_year"])[["map_before", "map_now", "HYDE"]].mean()
        print(k, len(e), "counts, mean of the countries", e.groupby("country").mean().mean().round(2).to_dict(), "closer than HYDE before", int((e.map_before < e.HYDE).sum()), "now", int((e.map_now < e.HYDE).sum()))


def new_counts() -> list[tuple[str, int]]:
    """Country and year of every count in older_counts.csv."""
    c = tables()[0]
    return sorted(set(zip(c.country, c.year)))


if __name__ == "__main__":
    {"tests": tests, "before": before}.get("".join(sys.argv[1:]), write)()
