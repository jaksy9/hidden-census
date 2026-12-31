"""China in the open map: takes it over from a run of the pipeline, and works out its hidden counts.

    bash research/atlas/all.sh open                                             works out the open map in the work folder
    python open_map/how_it_was_made/china_rows.py                               takes over the rows of China, and nothing else
    python -m hidden_census rebuild --save                                      works out the map again
    python open_map/how_it_was_made/china_rows.py tests                         the 7 hidden counts of China, into tests.csv

Only China, because Italy and Austria have older counts here that the pipeline does not know (older_counts.py).
The public code cannot repeat the tests of China, because the borders of the old units may not be passed on. The rule is the same. Only the shares in the counted years are worked out here, again for every test, because a hidden count must not leave a trace in them."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

os.environ["HIDDEN_CENSUS_MAP"] = "open"   # without it the tests would silently be those of the full map
REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO), str(REPO / "research/atlas")]
import method
from hidden_census import openmap

MAP, NEW = REPO / "open_map", Path(method.B) / "export"
TESTS = [(1102, ()), (1207, (1290,)), (1223, (1207, 1290)), (1290, (1207,)), (1393, ()), (1102, (1207, 1290, 1393)), (1393, (1102, 1207, 1290))]


def take_over() -> None:
    read = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
    law, new = [json.loads((d / "range.json").read_text()) for d in (MAP, NEW)]   # looked at before any file is written
    if law["other"] != new["other"]:   # so since the hearths of Naples have their right year in the run (1561, not 1595)
        print("NOTE: the run has other widths of the ranges outside China. The open map keeps its own:", law["other"], "- the run:", new["other"])
    print("ranges that hold the hidden number, percent, open map and run (only China is taken over):", {k: (v, new["held_percent"][k]) for k, v in law["held_percent"].items() if v != new["held_percent"][k]})
    law["China"], law["held_percent"]["China"] = new["China"], new["held_percent"]["China"]
    for n in ("counts", "places"):
        old, new = read(MAP / f"{n}.csv"), read(NEW / f"{n}.csv")
        k, new = old.index[old.country == "China"], new[new.country == "China"]
        assert len(k) == k[-1] - k[0] + 1, "the rows of China do not stand together"
        pd.concat([old.loc[:k[0] - 1], new, old.loc[k[-1] + 1:]]).to_csv(MAP / f"{n}.csv", index=False)
        print(n, len(k), "rows of China before,", len(new), "now")
    old, new = read(MAP / "sources.csv"), read(NEW / "sources.csv").set_index("source_id")
    for i in sorted(set(new.index[new.index.str.fullmatch(r"(songshi|yuanshi)\d+")]) - set(old.source_id)):   # the numbers of another year in the same book
        k = old.index[old.source_id == i.rstrip("0123456789")].item()
        old = pd.concat([old.loc[:k], new.loc[[i]].reset_index(), old.loc[k + 1:]], ignore_index=True)
    old.to_csv(MAP / "sources.csv", index=False)
    (MAP / "china_shares.csv").write_bytes((NEW / "china_shares.csv").read_bytes())
    (MAP / "range.json").write_text(json.dumps(law, indent=1))
    old, new = [json.loads((d / "datapackage.json").read_text()) for d in (MAP, NEW)]
    put = next(r for r in new["resources"] if r["name"] == "china_shares")
    old["resources"] = [put if r["name"] == "china_shares" else r for r in old["resources"]]
    (MAP / "datapackage.json").write_text(json.dumps(old, indent=1, ensure_ascii=False))


def tests() -> pd.DataFrame:
    rows = []
    bases = [i.replace("CHN:", "CNP:") for i in openmap.Country("China").ids]
    hyde = lambda y: method.hb(y).reindex(bases).fillna(0).values
    land = method.BS.reindex(bases).l.fillna(0).values

    def background(y):   # the same as in the public code, from the cells themselves
        h = method.hs(y).reindex(bases).fillna(0).values
        return np.log(.8 * h / h.sum() + .2 * land / land.sum() + 1e-9)

    for year, also in TESTS:
        c = method.CO[(method.CO.country == "China") & (method.CO.year == year) & ~method.CO.scheme.str.startswith("joined")].set_index(["scheme", "unit"]).value
        p = method.PA[(method.PA.country == "China") & method.PA.scheme.isin({s for s, _ in c.index}) & method.PA.base.isin(bases)]
        un = [u for s, u in c.index if u in set(p.unit)]
        W = np.zeros((len(un), len(bases)))
        W[p.unit.map({u: k for k, u in enumerate(un)}).values, p.base.map({b: k for k, b in enumerate(bases)}).values] = p.weight.values
        v = c.droplevel(0).reindex(un).values.astype(float)
        shares = method.Country("China", bases, hide=(year, *also)).P
        wrong = lambda e: round(float(50 * np.abs(v / v.sum() - e / e.sum()).sum()), 1)
        ys = sorted(shares)
        t, k = np.array(ys, float), lambda d: openmap.A + np.exp(-np.abs(d) / openmap.TAU)
        w = np.linalg.solve(k(t[:, None] - t[None]) + 1e-9 * np.eye(len(t)), k(t - year))
        rule = np.exp(background(year) + w @ (np.log(np.maximum([shares[a] for a in ys], 1e-9)) - np.array([background(a) for a in ys])))
        near, before, after = min(ys, key=lambda a: abs(a - year)), [y for y in ys if y < year], [y for y in ys if y > year]
        line = shares[near]
        if before and after:
            f = (year - before[-1]) / (after[0] - before[-1])
            line = np.exp((1 - f) * np.log(np.maximum(shares[before[-1]], 1e-9)) + f * np.log(np.maximum(shares[after[0]], 1e-9)))
        rows.append(("China", year, " ".join(map(str, also)), len(un), abs(near - year), wrong(W @ rule), wrong(W @ line), wrong(W @ shares[near]), wrong(W @ np.exp(background(year))), wrong(W @ hyde(year))))
    return pd.DataFrame(rows, columns="country hidden_year also_hidden units years_to_closest_count our_rule straight_line closest_count_copied background_only HYDE".split())


if __name__ == "__main__":
    if sys.argv[1:] != ["tests"]:
        take_over()
    else:
        f, new = MAP / "tests.csv", tests()
        old = pd.read_csv(f, dtype=str, keep_default_na=False)
        print("before\n", old[old.country == "China"].iloc[:, 1:10].to_string(index=False), "\nnow\n", new.iloc[:, 1:].to_string(index=False))
        k = [old.index[(old.country == "China") & (old.hidden_year == str(r.hidden_year)) & (old.also_hidden == r.also_hidden)].item() for r in new.itertuples()]
        old.loc[k, new.columns] = new.astype(str).values
        old.to_csv(f, index=False)
