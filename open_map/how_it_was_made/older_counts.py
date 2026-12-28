"""Older counts for Italy, Austria and Switzerland: puts the numbers of older_counts.csv on the map.

    python open_map/how_it_was_made/older_counts.py          writes counts.csv, places.csv, printed_counts.csv and sources.csv
    python -m hidden_census rebuild --save                   works out the map again
    python open_map/how_it_was_made/older_counts.py tests    hides the counts again and writes tests.csv

It takes its own rows out first, so it can run again at any time, also after a merge.
older_counts.csv holds every number as printed. "count", "year" and "unit_on_map" say where it goes; empty means that it is not used, and "remark" says why.
PLACES says which regions of today lie in an old unit, and which part of their people (1 if nothing is said). The parts follow the counts of 1763 to 1817, never a test."""
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
MAP = HERE.parent

SOURCES = {
    "mazzella": ("S. Mazzella, Descrittione del Regno di Napoli, 1601, page 324; he gives no year, 1561 is from Beloch 1888, pages 9 and 12", "https://archive.org/details/bub_gb_GeNosdvCoM0C", "public domain"),
    "beloch": ("K. J. Beloch, La popolazione d'Italia nei secoli XVI, XVII e XVIII, Bulletin de l'Institut international de statistique 3, 1888, pages 1 to 42", "https://archive.org/details/bulletindelinst01unkngoog", "public domain"),
}

NAPLES = """Principato Citra: Salerno
Principato Ultra: Avellino, Benevento
Basilicata: Potenza, Matera
Calabria Citra: Cosenza
Calabria Ultra: Crotone, Catanzaro, Vibo Valentia, Reggio Calabria
Terra d'Otranto: Lecce, Brindisi, Taranto
Terra di Bari: Bari, Barletta-Andria-Trani
Capitanata: Foggia
Abruzzo Citra: Chieti, Pescara .4
Abruzzo Ultra: L'Aquila, Teramo, Pescara .6
Abruzzo: Chieti, Pescara, L'Aquila, Teramo
Molise: Campobasso, Isernia
Terra di Lavoro with Naples and its villages: Caserta, Napoli, Latina .35, Frosinone .4"""

# count without its year: (prefix of the region ids, country, places)
PLACES = {
    "provinces of Naples": ("ITA", "Italy", NAPLES),
}
# parts that differ in one year: (count, unit, region): part
OTHER_PARTS = {}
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
        n, as_printed, what, source = sum(map(number, g.as_printed)), " + ".join(g.as_printed), g.counted.iloc[0], g.source_id.iloc[0]
        n = round(n, 1)
        counts.append((country, name, year, unit, n, what, KIND.get(what, "count"), source))
        printed.append((country, year, unit, as_printed, n, what, source))
        for r in dict(x.split(": ") for x in where.splitlines())[unit].split(", "):
            m = re.fullmatch(r"(.*?)(?: (\.\d+))?", r)
            places.append((country, name, unit, f"{prefix}:{m[1]}", OTHER_PARTS.get((name, unit, m[1]), float(m[2] or 1))))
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
    for c, y in new_counts():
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


def new_counts() -> list[tuple[str, int]]:
    """Country and year of every count in older_counts.csv."""
    c = tables()[0]
    return sorted(set(zip(c.country, c.year)))


if __name__ == "__main__":
    tests() if sys.argv[1:] == ["tests"] else write()
