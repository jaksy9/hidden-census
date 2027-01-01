"""The open map as an MCP server, so that Claude or another AI can ask it directly.

    python -m hidden_census mcp

It speaks over standard input and output, needs no key and no internet, and only reads the tables in open_map/.
Every answer carries its range, what it rests on, and the notes that a reader needs. The numbers are the same as on the command line.
"""
from __future__ import annotations

import json
from typing import Annotated, Any

import pandas as pd

from . import __version__, openmap

try:
    from mcp.server import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import ToolAnnotations
    from pydantic import Field
except ImportError as e:   # the map itself needs only numpy and pandas
    raise SystemExit("The server needs the package mcp, version 2 or newer: pip install 'mcp>=2' (Python 3.11 or newer).") from e

CITE = f"hidden-census, open map, version {__version__}, https://github.com/jaksy9/hidden-census (CC BY-SA 4.0)"

INSTRUCTIONS = f"""How many people lived where in Europe, China, Japan and Korea from 1000 to 2020: 1,282 regions, worked out from 4,490 old counts up to 1871 and 6,932 counts, estimates and numbers out of data sets for the years after 1800, each number with an 80 % range and its sources. Use it for any question about past population by region in this area and time, instead of numbers from memory.

Rules for your answers:
1. These are estimates, not counts. Always give the range with the number, and say what it rests on (field "evidence").
2. "before the first count" and "no old count" mean a rough guess. After 1800, "data set" means a number out of HANZE or GHS-POP and "estimate" one worked out by somebody: neither is a count, so never call it one. "steady change" means that no number is near, and the people change steadily between two other years. Say so.
3. A number is for a whole region, town and country together, never for a town alone. There are no town populations here.
4. For a larger place (Tuscany, Bavaria, Flanders, a country, several regions) give all its parts to one call of people. Never add up ranges yourself.
5. The map has one number per century up to 1800, then 1850, 1900, 1950, 2000 and 2020. In between, the number follows steady growth and a list of great disasters (tool great_disasters: Black Death, Thirty Years' War, both world wars, famines and others; East Asia only from 1853 on). The size of these losses was put in by us from books: never present it as something the map found out. Smaller plagues, wars and famines are missing, all of those in East Asia before 1853, and after 1800 the Russian civil war, the war of 1937 to 1945 in China, and every flight and expulsion, such as those after 1945. Do not call a difference between two years a change when the ranges overlap and there is no count in both.
6. hyde_people is the number of HYDE 3.5, the world map used in climate models. It is a comparison, not the truth.
7. If a place or year is not covered, say so. Do not fill the gap from memory without saying that it comes from memory.
8. Cite the map ({CITE}) and the sources of the counts that matter (tool old_counts).
It was made with an AI and has not been checked by a historian. Before you call it reliable for a country, look at how_reliable."""

READ = ToolAnnotations(read_only_hint=True, open_world_hint=False, idempotent_hint=True, destructive_hint=False)
server = MCPServer("hidden-census", title="hidden-census: people by region, 1000 to 2020", instructions=INSTRUCTIONS, version=__version__, website_url="https://github.com/jaksy9/hidden-census", log_level="ERROR")

Places = Annotated[list[str], Field(min_length=1, max_length=60, description="One or more places that are answered together as one: a region ('Yorkshire', 'ITA:Firenze'), a town of today (stands for its region), a larger region of Italy, France or Spain ('Tuscany'), a Chinese province of 1820 ('Sichuan'), a state of today ('Scotland', 'Greece'), 'Europe', 'East Asia', 'Scandinavia', 'Low Countries', 'Iberia', 'Great Britain', or coordinates ('48.2, 16.4', not in China).")]
Year = Annotated[int, Field(ge=1000, le=2020, description="A year from 1000 to 2020.")]
CountryName = Annotated[str, Field(description="One of the map's 30 countries or groups of countries, such as 'Italy', 'England and Wales', 'Balkans', 'China'. how_reliable lists them.")]


def _ask(f, *a, **k):
    """A question that cannot be answered goes back to the AI as plain words."""
    try:
        return f(*a, **k)
    except (LookupError, ValueError) as e:
        raise ToolError(str(e.args[0]) if e.args else str(e)) from e


def _csv(d: pd.DataFrame, head: str, notes=()) -> str:
    """A table costs an AI far fewer tokens as CSV than as JSON."""
    return "\n".join([head, "", d.to_csv(index=False).strip(), "", *notes]).strip()


@server.tool(title="People of a place in a year", annotations=READ)
def people(places: Places, year: Year) -> dict[str, Any]:
    """How many people lived in a region, a larger region, a country, or several places together, in a year from 1000 to 2020. Returns the estimate, its 80 % range, HYDE's number, the evidence, and for a single region the old counts behind it with their sources."""
    if len(places) == 1:
        hit = _ask(openmap.resolve, places[0])
        if len(hit) == 1:   # a single region: everything we know
            p = places[0]
            out = _ask(openmap.people, p if len(openmap.find(p)) == 1 else hit.region_id.iloc[0], year)
            return json.loads(json.dumps(out)) | {"cite": CITE}
    return json.loads(json.dumps(_ask(openmap.area, places, year))) | {"cite": CITE}


@server.tool(title="People of a place through the centuries", annotations=READ, structured_output=False)
def people_over_time(places: Places, years: Annotated[list[Year], Field(max_length=40, description="Leave out for all 14 years of the map, or give years, such as 1300, 1340, 1351, 1377, 1400.")] = openmap.YEARS) -> str:
    """The same for all 14 years of the map (every century from 1000 to 1800, then 1850, 1900, 1950, 2000 and 2020), or for the years you give, as a table with ranges, and the years for which there is a count."""
    d = _ask(openmap.over_time, places, years)
    counted, other, later = d.attrs["counts"], d.attrs["other"], any(y > 1800 for y in years)
    return _csv(d, f"{' + '.join(places)}: people through time, with 80 % range", [
        "Years with a count that covers at least a part of it: " + (", ".join(map(str, counted)) if counted else "none") + ".",
        *(["Years with only a number out of a data set (HANZE, GHS-POP) or an estimate: " + ", ".join(map(str, other)) + "."] if other else []),
        "percent_with_a_close_count: share of these people who live in regions with a count within 60 years (up to 1800) or 15 years (after 1800). Up to 1800, a number where it is low is a rough guess."
        + (" percent_with_a_close_number: the same, with the numbers out of data sets and the estimates. Where that is low after 1800, the people change steadily between two other years." if later else ""),
        *([f"No old book settles the number of 1393 for this place or a part of it, so the range is wider in {', '.join(map(str, d.attrs['unsettled']))}."] if d.attrs["unsettled"] else []),
        *(["Between the years of the map the numbers follow steady growth and the great disasters that it knows (great_disasters). Their size was put in from books, it is not a finding of the map."] if any(y not in openmap.YEARS for y in years) else []),
        *([openmap.INCOMPLETE] if any(y > 1800 and y not in openmap.YEARS for y in years) else []),
        *(["From 1800 to the first count after it some regions jump, because the two numbers do not fit together. people says so for a single region."] if later and 1800 in years else []),
        "The ranges of two years move together. A difference is a finding only if there are counts near both, or if the ranges do not overlap.",
        *[v for k, v in openmap.PARTLY.items() if k in places]])


@server.tool(title="All regions of a country in a year", annotations=READ, structured_output=False)
def list_regions(country: Annotated[str, Field(description="A country, state, larger region or Chinese province, such as 'Italy', 'Scotland', 'Tuscany', 'Sichuan'.")],
                 century: Annotated[int, Field(description="A year of the map: 1000, 1100, 1200 ... 1800, 1850, 1900, 1950, 2000 or 2020")] = 1500) -> str:
    """The regions of a country, with their numbers for one year of the map. Use it to find the names and ids of regions, or to compare regions with each other."""
    if century not in openmap.YEARS:
        raise ToolError("Give a year of the map: a full century (1000, 1100, 1200 ... 1800), 1850, 1900, 1950, 2000 or 2020. For other years use people.")
    r = _ask(openmap.regions, country)
    if r.empty:
        raise ToolError(f"No country or larger region called {country!r}. Countries: {', '.join(openmap.table('countries').country.unique())}.")
    e = openmap.table("estimates")
    e = e[(e.year == century) & e.region_id.isin(r.region_id)].sort_values("people", ascending=False)
    d = e.merge(r[["region_id", "larger_region", "province_1820"]], on="region_id")
    d["part_of"] = d.larger_region.fillna(d.province_1820)
    d = d[["region_id", "region", *(["part_of"] if d.part_of.notna().any() else []), "people", "low", "high", "hyde_people", "evidence", "closest_count"]]
    if d.closest_count.notna().any():
        d["closest_count"] = d.closest_count.astype("Int64")
    open_ = [f"{n} ({i})" for i, n in zip(r.region_id, r.region) if i in set(openmap.unsettled(r, century, one_by_one=True))]
    return _csv(d, f"{country}: {len(d)} regions in {century}", ["Each number is for a whole region, town and country together. For the sum of several regions ask people with all of them, so that the range is right.",
        *(["A number out of a data set (HANZE, GHS-POP) or an estimate is not a count."] if century > 1800 else []),
        *([f"No old book settles the number of 1393 for these, so their ranges are wider: {', '.join(open_)}."] if open_ else [])])


@server.tool(title="Old counts behind a region", annotations=READ, structured_output=False)
def old_counts(place: Annotated[str, Field(description="A region, region_id or town.")]) -> str:
    """The counts that cover a region, from the oldest to 2022: year, the old unit, the number, what was counted (hearths, taxpayers, people ...), the source, its link and licence. After 1800, kind says if it is a count, an estimate or a number out of a data set (HANZE, GHS-POP), which is not a count. Use it to cite, or to judge a number yourself."""
    r = _ask(openmap._one, place, None, None)
    d = openmap.counts(r.region_id)
    d = d[d.unit != "rest"]
    if d.empty:
        return f"{r.region} ({r.country}): there is no count of this region in the map."
    src = d[["source", "link", "licence"]].drop_duplicates().reset_index(drop=True)
    d = d.assign(source=[int(src[src.source == x].index[0]) + 1 for x in d.source], part=d.part.fillna("not given")).drop(columns=["link", "licence"])
    return _csv(d, f"{r.region} ({r.region_id}, {r.country}): counts", ["part: which part of the region lies in the old unit. kind: only after 1800; a data set or an estimate is not a count.", "Sources:", *[f"{i + 1}. {a} {b if isinstance(b, str) else ''} ({c})" for i, (a, b, c) in enumerate(src.values)]])


@server.tool(title="Great disasters the map knows", annotations=READ, structured_output=False)
def great_disasters(place: Annotated[str | None, Field(description="A region, town, larger region or country. Leave out for all of them.")] = None) -> str:
    """The plagues, wars, famines and expulsions that the map uses between two of its years, in Europe from 1315 to 1945 and in East Asia only from 1853 on: years, share of the people lost with a low and a high estimate, and the source."""
    d = _ask(openmap.disasters, place)
    if d.empty:
        return f"{place}: the map knows no great disaster here. That does not mean that there was none. Before 1853 its list holds only Europe."
    return _csv(d, f"{place or 'Europe and East Asia'}: great disasters that the map knows", ["share_lost, low, high: 0.4 means that 40 % of the people were lost, by death or flight.", "Rough numbers from books, one for a whole area. The map takes a smaller or larger loss where the book does not fit the people at the two ends of the century, or after 1800 the counts before and after; people shows it for a single region (percent_lost_on_the_map). The list is not complete: no usable number was found for Denmark 1657 to 1660, Russia around 1600, Ukraine, Hungary under the Ottomans, Sardinia and Genoa.", openmap.INCOMPLETE])


@server.tool(title="Compare with HYDE", annotations=READ, structured_output=False)
def compare_with_hyde(country: Annotated[str, Field(description="A country, state, larger region or Chinese province.")], year: Year,
                      rows: Annotated[int, Field(ge=1, le=300, description="How many regions to show, largest differences first.")] = 20) -> str:
    """Our map beside HYDE 3.5, region by region: how many percent of the people the two put in different regions, and where they differ most. For the closest year of the map."""
    d = _ask(openmap.compare_with_hyde, country, year)
    if d.empty:
        raise ToolError(f"No country or larger region called {country!r}.")
    return _csv(d.head(rows), f"{country}, {d.year.iloc[0]}: {d.attrs['percent_elsewhere']} % of the people live in another region than in HYDE. {min(rows, len(d))} of {len(d)} regions, largest differences first", [
        "percent_of_all: share of the people of this area; difference in percentage points. A difference does not say who is right; hide_a_count and how_reliable do.",
        *([openmap.UNCERTAIN] if "note" in d and d.head(rows).note.any() else [])])


@server.tool(title="Test the map on a count", annotations=READ, structured_output=False)
def hide_a_count(country: CountryName, year: Annotated[int, Field(description="The year of a count of this country.")],
                 also_hide: Annotated[list[int], Field(description="Up to 1800: other counts to hide too, for example of about the same time. After 1800 all numbers of the same country within 15 years are hidden by themselves.")] = []) -> str:
    """Tests the map: takes one count away, works it out from the others, and shows how many percent of the people land in the wrong region, for our rule and for HYDE. Up to 1800 not for China, whose old borders may not be passed on. With a wrong year it answers with the years that exist."""
    x = _ask(openmap.hide, country, year, also_hide)
    d = x.pop("by_unit")
    if "ranges_held" in x:      # a number that came in with the years after 1800
        d["percent_off"] = (100 * (d.our_rule / d.counted - 1)).round(1)
        d = d.sort_values("percent_off", key=abs, ascending=False)
        for k in ("counted", "our_rule", "HYDE"):
            d[k] = d[k].round().astype("Int64")
        wrong, off = ({k: v for k, v in (x.pop(q) or {}).items() if v == v and v is not None} for q in ("wrong", "total_off"))
        said = lambda v: ", ".join(f"{k} {n}" for k, n in v.items())
        return _csv(d.head(25), f"{x['country']}, hidden: {x['hidden']} ({x['kind']}, {x['units']} units). Percent of the people in the wrong unit: {said(wrong) or 'only one unit, so not to be told'}", [
            f"The {min(25, len(d))} largest misses of {len(d)} units, in people. Percent that the total was off: {said(off)}.",
            f"Our range held {x['ranges_held']} of the {x['units']} units (it should be 8 of 10). Years to the closest number left: {x['years_to_closest_number']}." + (f" Hidden too: {', '.join(x['also_hidden'])}." if x["also_hidden"] else ""),
            *(["This is not a count, but " + ("a number out of a data set" if x["kind"] == "data set" else "an estimate") + ", so a miss says less."] if x["kind"] != "count" else []),
            "A count is not the truth either, and HYDE may already know it."])
    d["miss"] = (d.our_rule - d.counted).round(2)
    d = d.sort_values("miss", key=abs, ascending=False)
    x = {k: v for k, v in x.items() if v not in ([], None)}
    return _csv(d.head(25), "Percent of the people in the wrong old unit: " + ", ".join(f"{k} {v}" for k, v in x.items()), [f"The {min(25, len(d))} largest misses of {len(d)} units, in percent of all people. A count is not the truth either."])


@server.tool(title="How reliable the map is", annotations=READ, structured_output=False)
def how_reliable(country: Annotated[str | None, Field(description="Leave out for all countries.")] = None) -> str:
    """The map's own record: for every country how it did on hidden counts, HYDE beside it, how often its ranges held, which years have counts, and the known weak points. Look here before you rely on the map for a country."""
    T, C, held = openmap.table("tests"), openmap.table("counts"), openmap._range()["held_percent"]
    L, later = openmap.table("tests_after_1800"), openmap.table("counts_after_1800")
    mean = lambda v: round(v.mean(), 1) if v.notna().any() else None
    names = list(openmap.table("countries").country.unique())
    if country is not None:
        names = [_ask(openmap.country, country, 1500)["country"]]
    C = C[C.unit != "rest"]
    rows = []
    for n in names:
        t = T[T.country == n]
        years = sorted({int(y) for y in C.year[C.country == n]} | {int(y) for y in later.year[(later.country == n) & (later.kind == "count")]})
        rows.append(dict(country=n, regions=int((openmap.table("regions").country == n).sum()), hidden_counts=len(t), wrong_region_percent=round(t.our_rule.mean(), 1) if len(t) else None, HYDE_percent=round(t.HYDE.mean(), 1) if len(t) else None,
                         ranges_held_percent=held.get(n), years_with_counts=" ".join(map(str, years)) or "none"))
        t = L[L.country == n]
        q = t.dropna(subset=["our_rule"])      # a count with one unit for the whole country says nothing about where people lived
        k = q[q.kind == "count"]
        rows[-1] |= dict(after_1800_hidden_counts=len(k), after_1800_wrong_unit_percent=mean(k.our_rule), after_1800_HYDE_percent=mean(k.HYDE), after_1800_all_hidden=len(q), after_1800_all_wrong_unit_percent=mean(q.our_rule), after_1800_all_HYDE_percent=mean(q.HYDE),
                         after_1800_ranges_held_percent=round(100 * t.ranges_held.sum() / t.units.sum()) if len(t) else None)
    d = pd.DataFrame(rows)
    for c in ("ranges_held_percent", "after_1800_ranges_held_percent"):
        d[c] = d[c].astype("Int64")
    a, k = L.dropna(subset=["our_rule"]), L[(L.kind == "count")].dropna(subset=["our_rule"])
    by = lambda q, c: q.groupby("country")[c].mean().mean()
    return _csv(d, "Record on hidden counts" + (f": {names[0]}" if country else ""), [
        "wrong_region_percent: people put into the wrong old unit when a count was hidden and worked out from the others (mean of its tests). ranges_held_percent should be 80; well below means the ranges are too narrow there. For Italy, Austria, France and Hungary it was measured before their older counts came in. Empty: not tested.",
        "All countries up to 1800: 9.2 % against 14.3 % for HYDE, closer than HYDE in 65 of 72 hidden counts. This was not a blind test. Copying the closest other count gives 9.9 %, so the gain comes from the counts, not from our rule.",
        "This tests where the people of a country lived. In the years between two centuries, the list of great disasters brings the totals closer to published ones: the north and centre of Italy by decade 6.7 % off instead of 8.6 %, Germany 4.1 % instead of 5.4 %. It does not change where people lived for the better or the worse (9.3 % on 34 hidden counts, with and without). These tests are from before the older counts for Italy and Austria came in.",
        f"After 1800, mean of the countries: {by(k, 'our_rule'):.1f} % against {by(k, 'HYDE'):.1f} % for HYDE on {len(k)} hidden counts, closer in {(k.our_rule < k.HYDE).sum()}. Copying the closest other number gives {by(k, 'closest_number_copied'):.1f} %. With the estimates and the numbers out of data sets, {len(a)} in all: {by(a, 'our_rule'):.1f} % against {by(a, 'HYDE'):.1f} %, closer in {(a.our_rule < a.HYDE).sum()}. Everything of the same country within 15 years was hidden too, also from the map of 1800. Without the counts whose old districts divide the map of 1800 (behind_1800 in tests_after_1800.csv): {by(k[~k.behind_1800], 'our_rule'):.1f} % against {by(k[~k.behind_1800], 'HYDE'):.1f} % on {(~k.behind_1800).sum()} counts. Only counts with two or more units are in these numbers. The columns with all_ hold also these numbers, which are no real test. HYDE knows many later censuses itself. after_1800_ranges_held_percent is of all hidden numbers.",
        "Weak points after 1800: China has no count after 1800 that we may use, only estimates by prefecture for 1820, 1850, 1910 and 1919, of which the last two contradict each other, and nothing around 1950 but the rough grid of 1975 and a total of the United Nations. 2000 and 2020 come mostly out of data sets, in China, Ukraine, Belarus, Moldova and Korea out of the grid GHS-POP. In Central Greece, Heilongjiang and some others the number of 1800 may not fit the first count after it, and in Tibet, Istanbul and others it rests on no count, so a jump there is no finding. Where there is no number within 15 years, people change steadily: in 1950 this is 43 % of all people, all of them in today's China.",
        "Weak points up to 1800: before 1100 almost everything is a rough guess. Italy has counts from 1505 on, but most cover only one of its old states; Sicily, Sardinia, Piedmont, Genoa and Tuscany have only totals; Modena, Reggio Emilia, Parma, Piacenza and Sondrio have none before 1800. Austria has none before 1754 (Upper Austria before 1786) except estimates for Lower Austria. In China, 87 of 269 prefectures have no sure number in 1393 (Yunnan, Guizhou, native and garrison land, the northern and western border), so most of their ranges are wide, and 45 of the 284 numbers of the count of 1102 are of about 1080: old_counts gives their year. Switzerland has counts around 1749, 1768 and 1798, all cantons only around 1798, and around 1678 only for Zürich, Solothurn and Appenzell Ausserrhoden. Hungary 1495 lacks the south and the Saxon and Székely lands, and the tax list of 1720 missed many people. France in 1700: most provinces are divided by the hearths of their tax districts, Burgundy has no number that holds and is a rough guess, and Flanders is only roughly right. Totals of countries are historians' estimates. Hearths and taxpayers stand for people, with one number of people per hearth for a whole country.",
        "Made with an AI. No historian or demographer has checked it.", "Cite: " + CITE])


def main() -> None:
    server.run("stdio")


if __name__ == "__main__":
    main()
