"""Step 3 of docs/plan-timespan.md: the counts after 1800 go from research/timespan/counts/ into the open map.

  python open_map/how_it_was_made/after_1800.py            writes counts_after_1800.csv, places_after_1800.csv and totals_after_1800.csv
  python open_map/how_it_was_made/after_1800.py --check    says only whether they are up to date

Nothing is counted again here. The seven parts of step 2 are put together, LEFT_OUT drops what a better number replaces, and `raised_by` brings four tables that
missed many people to a published total (Korea 1911 and 1938, China 1910 and 1919). `kind` says what a number is: count, data set (HANZE 2 and the grid GHS-POP, which are no counts), or estimate."""
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
MAP = HERE.parent
PARTS = HERE.parents[1] / "research/timespan/counts"
CHINA = ["China", "Manchuria and Inner Mongolia", "Xinjiang, Tibet and Qinghai"]
# (count, region or None for all): why
LEFT_OUT = {
    ("East Prussia 1846", None): "the count of 1849 is nearer to 1850 and by district",
    ("oblasts of the USSR 1974", None): "worked out by the office, and the census of 1970 is there",
    ("republics of the USSR 1974", None): "worked out by the office, and the census of 1970 is there",
    ("HANZE 2, 1870", "DEU:Rheinland-Pfalz"): "does not fit the counts of 1849 and 1900 (part 4)",
    ("HANZE 2, 1870", "DEU:Saarland"): "does not fit the counts of 1849 and 1900 (part 4)",
    ("HANZE 2, 1870", "POL:Lubusz"): "does not fit the counts of 1849 and 1900 (part 4)",
}
# Published totals. China: with Taiwan, Hong Kong and Macau. Two books where nobody counted: the number is their middle, the range goes from one to the other and is at least 8 % wide on both sides
BOOKS = {  # year: (McEvedy and Jones 1978, Gapminder: China and Taiwan)
    1875: (415_000_000, 361_066_568 + 2_358_645), 1900: (475_000_000, 395_929_430 + 2_809_533), 1925: (530_000_000, 473_684_764 + 3_987_618)}
UN1950 = {"China": 544_044_358 + 1_978_342 + 196_654 + 7_596_530, "Korea": 19_757_321 + 11_116_736, "Ukraine": 37_310_887, "Belarus": 7_127_595, "Moldova": 2_528_360, "Russia": 103_392_360}
RSFSR = {1939: 108_377_000, 1959: 117_534_000}     # the whole of Soviet Russia, volume of 1975, page 14
TAIWAN = {1850: 2_200_492, 1900: 2_809_533, 1910: 3_228_010, 1919: 3_594_336, 1950: 7_596_530}      # Gapminder, and for 1950 the United Nations. Our region Taiwan Fu holds the whole island: the grid counts 16.5 million there in 1975, Gapminder 16.4 on Taiwan
KOREA = {1910: 16_467_610, 1915: 17_905_283, 1935: 22_899_038, 1940: 24_326_327}      # Cha and Kim 2012, table 3


def line(d: dict, y: int) -> float:
    """Steady growth between two known years."""
    a, b = max(k for k in d if k <= y), min(k for k in d if k >= y)
    return float(d[a]) if a == b else float(np.exp(np.interp(y, [a, b], np.log([d[a], d[b]]))))


def parts() -> tuple[pd.DataFrame, pd.DataFrame]:
    C, P = [], []
    for d in (PARTS, *(PARTS / n for n in ("hanze", "censuses", "before_1870", "eastern_1900", "east_asia", "rest"))):
        c, p = pd.read_csv(d / "counts.csv"), pd.read_csv(d / "places.csv")
        two = c.groupby(["country", "count"]).year.nunique()      # one name for several years: the year goes into the name
        two = set(two[two > 1].index)
        y = c[["country", "count", "unit", "year"]].drop_duplicates()
        p = p.drop_duplicates().merge(y, on=["country", "count", "unit"], validate="many_to_many" if two else "many_to_one")
        for t in (c, p):
            n = [f"{a} {b}" if (k, a) in two else a for k, a, b in zip(t.country, t["count"], t.year)]
            t["count"] = n
        C.append(c)
        P.append(p)
    C, P = pd.concat(C, ignore_index=True), pd.concat(P, ignore_index=True)
    assert not C.duplicated(["country", "count", "unit"]).any() and not P.duplicated(["country", "count", "unit", "region_id"]).any()
    return C, P


def korea_1975(C, P):
    """The grid of 1975 for Korea: without it nothing stands between 1944 and 2000. Seoul and Gyeonggi apart, as in 2000."""
    a, b = C[(C.country == "Korea") & (C["count"] == "grid of 2000")].copy(), P[(P.country == "Korea") & (P["count"] == "grid of 2000")].copy()
    g = pd.read_csv(PARTS / "rest/people.csv").set_index("region_id")
    r = b.set_index("unit").region_id
    a["number"], a["year"], a["count"] = [float(g.provinces_1975[r[u]]) for u in a.unit], 1975, "grid of 1975"
    b["count"], b["year"] = "grid of 1975", 1975
    return pd.concat([C, a], ignore_index=True), pd.concat([P, b], ignore_index=True)


def china_1820():
    """The shares of 1820 as they are in china_shares.csv, because the borders of the old units may not be passed on. An estimate and not a count: the provinces have the totals of Broadberry and Guan, between their 1770 and 1850, and only inside a province the handbook of 1820 divides."""
    s = pd.read_csv(MAP / "china_shares.csv")
    s = s[(s.year == 1820) & (s.covered >= .5)]
    c = pd.read_csv(MAP / "counts.csv")
    c = c[(c.country == "China") & (c.year == 1820)]
    all_ = pd.read_csv(MAP / "china_shares.csv").query("year == 1820").share.sum()
    n = (s.share / all_ * c.number.sum()).round(0)
    C = pd.DataFrame(dict(country="China", count="China 1820", year=1820, unit=s.region_id, number=n, counted="people of all ages with the garrisons: every province by Broadberry and Guan 2026, between their numbers of 1770 and 1850, and inside a province the handbook of 1820 (china_shares.csv)", kind="estimate", source_id="qing;broadberry2026"))
    return C, pd.DataFrame(dict(country="China", count="China 1820", unit=s.region_id, region_id=s.region_id, part=1., year=1820))


def taiwan():
    """No table of China holds Taiwan between 1820 and 1975, so its own totals stand for it."""
    C = pd.DataFrame([dict(country="China", count=f"Taiwan {y}", year=y, unit="Taiwan", number=n, counted="people, estimate for the whole island", kind="estimate", source_id="un_wpp2024" if y == 1950 else "gapminder2022") for y, n in TAIWAN.items()])
    return C, pd.DataFrame(dict(country="China", count=C["count"], unit="Taiwan", region_id="CHN:223", part=1., year=C.year))


def raise_china(C, P, T):
    """The tables of 1910 (without children under 6) and 1919 miss many people and contradict each other. Each is raised to the total of its year, and then every one of the 18 provinces gets the middle of both (geometric).
    The lands that a table leaves out are taken off the total before: Taiwan by Gapminder, the others by steady growth between 1850 and 1975."""
    N = P[P.country.isin(CHINA)].merge(C[["country", "count", "unit", "number"]], on=["country", "count", "unit"]).drop_duplicates(["count", "region_id"]).set_index(["count", "region_id"]).number
    steady = lambda r, y: line({1850: N["China 1850", r], 1975: N["grid of 1975", r]}, y)
    prov = P[(P["count"] == "China 1910") & (P.country == "China")].set_index("region_id").unit
    out = {1910: TAIWAN[1910] + N["China 1910", "CHN:Xinjiang"], 1919: TAIWAN[1919] + steady("CHN:Xinjiang", 1919) + steady("CHN:Heilongjiang", 1919)}
    share, f = {}, {}
    for y in out:
        k = C[(C["count"] == f"China {y}") & (C.country != CHINA[2])]
        f[y] = (line(T, y) - out[y] - sum(steady(r, y) for r in ("CHN:Inner Mongol", "CHN:Qinghai", "CHN:Xizang"))) / k.number.sum()
        k = k[k.country == "China"]
        home = P[(P["count"] == f"China {y}") & (P.country == "China")].groupby("unit").region_id.first().map(prov)
        share[y] = (k.groupby(k.unit.map(home)).number.sum() / k.number.sum(), home)
    m = np.sqrt(share[1910][0] * share[1919][0])
    m /= m.sum()
    for y in out:
        i = (C["count"] == f"China {y}") & (C.country != CHINA[2])
        C.loc[i, "raised_by"], C.loc[i, "kind"] = round(f[y], 4), "estimate"
        i &= C.country == "China"
        C.loc[i, "raised_by"] = (C[i].unit.map(share[y][1]).map(m / share[y][0]) * f[y]).round(4)
    return C


def make() -> dict[str, pd.DataFrame]:
    C, P = parts()
    C, P = korea_1975(C, P)
    c, p = china_1820()
    tc, tp = taiwan()
    C, P = pd.concat([c, tc, C], ignore_index=True), pd.concat([p, tp, P], ignore_index=True)
    one = P.groupby(["country", "count", "unit"]).region_id.agg(lambda x: x.iloc[0] if len(x) == 1 else "")
    for (name, region), _ in LEFT_OUT.items():
        gone = {k for k, v in one[one.index.get_level_values(1) == name].items() if region in (None, v)} if region else set(one[one.index.get_level_values(1) == name].index)
        assert gone, (name, region)
        C = C[[k not in gone for k in zip(C.country, C["count"], C.unit)]]
        P = P[[k not in gone for k in zip(P.country, P["count"], P.unit)]]
    C["raised_by"] = 1.
    C.loc[C["count"].str.startswith("HANZE") | C["count"].str.startswith("grid of") | C.counted.str.contains("grid"), "kind"] = "data set"
    books = {1850: float(C[(C["count"] == "China 1850")].number.sum()) + TAIWAN[1850], **{y: sum(v) / 2 for y, v in BOOKS.items()}}
    C = raise_china(C, P, books)
    for y, n in ((1911, line({k: KOREA[k] for k in (1910, 1915)}, 1911)), (1938, line({k: KOREA[k] for k in (1935, 1940)}, 1938))):
        i = C["count"] == f"Korea {y}"
        C.loc[i, "raised_by"], C.loc[i, "kind"] = round(n / C[i].number.sum(), 4), "estimate"
    # totals for years in which a land has no count of its own
    rows, every = [], ";".join(CHINA)
    for y, v in BOOKS.items():
        m = sum(v) / 2
        rows.append((every, y, m, min(min(v), m / 1.08), max(max(v), m * 1.08), "mcevedy1978;gapminder2022", "middle of McEvedy and Jones and Gapminder, the range holds both"))
    un = "un_wpp2024"
    rows.append((every, 1950, UN1950["China"], UN1950["China"] / 1.05, UN1950["China"] * 1.05, un, "United Nations, with Hong Kong, Macau and Taiwan"))
    rows.append(("Korea", 1850, 16_400_000, 12_000_000, 17_500_000, "kwonshin1977", "Kwon and Shin, the source of our totals before 1800. The range is ours. Gapminder has 14.0 million, inside it, and McEvedy and Jones 9 million, far below it"))
    rows.append(("Korea", 1950, UN1950["Korea"], UN1950["Korea"] / 1.05, UN1950["Korea"] * 1.05, un, "United Nations, both states"))
    R = pd.read_csv(MAP / "regions.csv").set_index("region_id")
    for s in ("Ukraine", "Belarus", "Moldova"):
        rows.append((s + (";RUS:Crimea" if s == "Ukraine" else ""), 1950, UN1950[s], UN1950[s] / 1.05, UN1950[s] * 1.05, un, "United Nations" + (", with Crimea" if s == "Ukraine" else "")))
    k = P[P["count"].str.contains("oblasts of the USSR")].merge(C[["country", "count", "unit", "number"]], on=["country", "count", "unit"])
    k = k[(k.region_id.map(R.state_today) == "Russia") & ~k.region_id.isin(["RUS:Crimea"])]
    k = k.drop_duplicates(["count", "unit"])
    cut = k[k["count"].str.startswith("parts of")].number.sum() / RSFSR[1959]      # seven cut oblasts have a number of their own only in 1959
    part = [k[k["count"] == f"oblasts of the USSR {y}"].number.sum() / RSFSR[y] + cut for y in (1939, 1959)]
    n = UN1950["Russia"] * sum(part) / 2
    rows.append(("Russia;-RUS:Crimea", 1950, n, n / 1.07, n * 1.07, un + ";ussr1975", f"United Nations for all of Russia, times the part of its people on our map in 1939 and 1959 ({100 * part[0]:.1f} and {100 * part[1]:.1f} %; seven oblasts that the map cuts have their part of 1959 in both)"))
    T = pd.DataFrame(rows, columns=["where", "year", "people", "low", "high", "source_id", "how_we_got_the_number"])
    for c in ("people", "low", "high"):
        T[c] = T[c].round(-3).astype("int64")
    C = C[["country", "count", "year", "unit", "number", "raised_by", "counted", "kind", "source_id"]].sort_values(["country", "year", "count", "unit"], kind="stable")
    P = P[["country", "count", "unit", "region_id", "part"]].sort_values(["country", "count", "unit", "region_id"], kind="stable")
    return {"counts_after_1800": C, "places_after_1800": P, "totals_after_1800": T}


if __name__ == "__main__":
    bad = []
    for name, d in make().items():
        b = io.StringIO()
        d.to_csv(b, index=False, lineterminator="\n")
        f = MAP / f"{name}.csv"
        if "--check" in sys.argv:
            if not f.exists() or f.read_text(encoding="utf-8") != b.getvalue():
                bad.append(f.name)
        else:
            f.write_text(b.getvalue(), encoding="utf-8", newline="\n")
            print(f.name, len(d), "rows")
    if "--check" in sys.argv:
        print("not up to date: " + ", ".join(bad) if bad else "up to date")
        sys.exit(bool(bad))
