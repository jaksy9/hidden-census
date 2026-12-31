"""Hungary in 1720 and 1787: puts the old counties on the map.

    python open_map/how_it_was_made/hungary_counties.py          writes both counts into counts.csv, places.csv and sources.csv
    python open_map/how_it_was_made/hungary_counties.py place    works out hungary_parts.csv again (needs the work folder of the full map: research/atlas/README.md)

hungary_counties.csv is the table of G. Thirring, 1938, pages 35 and 36, as printed: all counties of the old Kingdom of Hungary, with the totals.
hungary_parts.csv says how the people of an old county are shared out over the counties of today: by the towns that lay in it, inside a county like the people of 1800 (HYDE, 90 %) and the land (10 %).
This is the same rule and the same list of towns as for the counts of 1495 and 1805 (central.py). "covered" is the part of a county of today that the old counties cover.
The numbers of 1720 come from the tax list of that year (I. Acsády, 1896) and are too low: 2.6 million people in Hungary and Transylvania, while other estimates of 1720 go up to 4.5 million (https://en.wikipedia.org/wiki/Demographics_of_Hungary). The map only uses the shares."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
MAP = HERE.parent

SOURCES = {"thirring": ("G. Thirring, Magyarország népessége II. József korában, Budapest 1938, pages 35 and 36: counties in 1787, and in 1720 after I. Acsády 1896", "https://real-eod.mtak.hu/4196/", "public domain")}
REPLACED = {"part 1720"}   # three areas of the south and the rest of the country, after a quotation of Acsády's table; now the whole table is here
COUNTED = {1720: ("people, worked out from taxed households, shared out over counties of today", "tax list"), 1787: ("people, shared out over counties of today", "count")}
# names of the counties in central_towns.py (Schwartner 1805); the same county had the same towns
SAME = {"Baranya": "Baranya", "Fejér": "Stuhlweissenburg", "Győr": "Raab", "Moson": "Wieselburg", "Komárom": "Komorn", "Esztergom": "Gran", "Somogy": "Sümegh", "Sopron": "Oedenburg", "Tolna": "Tolna", "Vas": "Eisenburg", "Veszprém": "Veszprim", "Zala": "Szala",
        "Árva": "Arva", "Bars": "Bars", "Hont": "Honth", "Liptó": "Lipto", "Nógrád": "Neograd", "Nyitra": "Neutra", "Pozsony": "Pressburg", "Trencsén": "Trentschin", "Túróc": "Thurocz", "Zólyom": "Zolyom",
        "Bács-Bodrog": "Bacs", "Békés": "Bekes", "Csanád": "Csanad", "Csongrád": "Csongrad", "Heves": "Heves", "Jász-Kunság": "Jazygien und Cumanien", "Pest": "Pest",
        "Abaúj-Torna": "Abaujvar + Torna", "Bereg": "Beregh", "Ugocsa": "Ugocsa", "Borsod": "Borsod", "Gömör-Kishont": "Gömör", "Sáros": "Saros", "Szepes": "Zips", "Ung": "Unghvar", "Zemplén": "Zemplin",
        "Bihar": "Bihar", "Hajdú": "Haiduken", "Máramaros": "Marmaros", "Szabolcs": "Szabolcs", "Szatmár": "Szathmar", "Arad": "Arad", "Krassó": "Krasso", "Temes": "Temesvar", "Torontál": "Torontal"}


def table() -> pd.DataFrame:
    return pd.read_csv(HERE / "hungary_counties.csv", dtype=str, keep_default_na=False)


def units(year: int) -> dict[str, float]:
    """The counties that have a number in this year; a brace in the book joins two or three."""
    t = table()
    t = t[(t.role == "unit") & (t.region != "Összefoglalás") & (t[f"people_{year}"] != "")]
    return dict(zip(t.unit, t[f"people_{year}"].astype(float)))


def place() -> None:
    sys.path[:0] = [str(HERE), str(HERE.parents[1] / "research" / "atlas")]
    import central
    rows = []
    for year in COUNTED:
        towns = {u: " ; ".join(central.h05[k] for x in u.split(" + ") for k in SAME[x].split(" + ")) for u in units(year)}
        used = {k for u in towns for x in u.split(" + ") for k in SAME[x].split(" + ")}
        towns["-"] = " ; ".join(s for k, s in central.h05.items() if k not in used)
        g = central.place(towns, central.near)
        g = g[g.unit != "-"].copy()
        g["share"] = .9 * g.h / g.groupby("unit").h.transform("sum").clip(lower=1e-9) + .1 * g.l / g.groupby("unit").l.transform("sum")
        covered = g[g.iso == "HUN"].groupby("base").w.sum()
        for r in g[(g.iso == "HUN") & g.base.map(covered).gt(.05)].itertuples():
            rows.append((year, r.unit, r.base, round(r.share, 4), min(1., round(covered[r.base], 3))))
    d = pd.DataFrame(rows, columns=["year", "old_county", "region_id", "share_of_its_people", "covered"])
    d = d[d.share_of_its_people > 0]
    d.to_csv(HERE / "hungary_parts.csv", index=False)
    print(len(d), "rows,", d.groupby("year").region_id.nunique().to_dict(), "counties of today")


def rows() -> tuple[pd.DataFrame, pd.DataFrame]:
    d = pd.read_csv(HERE / "hungary_parts.csv")
    d["people"] = [units(r.year)[r.old_county] * r.share_of_its_people for r in d.itertuples()]
    g = d.groupby(["year", "region_id"], as_index=False).agg(people=("people", "sum"), covered=("covered", "first"))
    name = g.region_id.str[4:]
    counts = pd.DataFrame(dict(country="Hungary", count=[f"counties {y}" for y in g.year], year=g.year, unit=name, number=g.people.round(1), counted=[COUNTED[y][0] for y in g.year], kind=[COUNTED[y][1] for y in g.year], source_id="thirring"))
    places = pd.DataFrame(dict(country="Hungary", count=counts["count"], unit=name, region_id=g.region_id, part=g.covered))
    return counts, places


def write() -> None:
    new = rows()
    names = REPLACED | set(new[0]["count"])
    for file, r in zip(("counts.csv", "places.csv"), new):
        old = pd.read_csv(MAP / file)
        mine = (old.country == "Hungary") & old["count"].isin(names)
        pd.concat([old[~mine], r], ignore_index=True).to_csv(MAP / file, index=False)
        print(file, len(old), "->", len(old) - mine.sum() + len(r), "rows")
    s = pd.read_csv(MAP / "sources.csv")
    for k, x in SOURCES.items():
        if k in set(s.source_id):
            s.loc[s.source_id == k, ["source", "link", "licence"]] = x
        else:
            s.loc[len(s)] = [k, *x]
    s.to_csv(MAP / "sources.csv", index=False)


if __name__ == "__main__":
    {"place": place}.get("".join(sys.argv[1:]), write)()
