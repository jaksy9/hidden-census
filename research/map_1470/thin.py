"""Step 5: how few counts are enough? Takes counts away from the countryside of 1470 and rebuilds the map from the rest.

Three ways to lose counts:
  villages     only some villages are known, scattered at random
  districts    only the totals of districts are known, of any size
  territories  only some whole territories are known, village by village
Run: python research/map_1470/thin.py --out DIR      (DIR holds the files of evidence.py)
Writes thinned.csv: one row per run and method.
"""
import argparse
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
import pandas as pd
from scipy.cluster.vq import kmeans2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fill  # noqa: E402

VILLAGES = (10, 25, 50, 100, 250, 500, 1000, 2500)
DISTRICTS = (1, 5, 10, 25, 50, 100, 250, 500, 1000)
TERRITORIES = (1, 2, 4, 8, 12)
REPEATS = 10
_d = {}


def load(out):
    p, e, t = (pd.read_pickle(out / f"{n}.pkl") for n in ("places", "evidence", "towns"))
    d = fill.rural(e, t, p)
    n = d.groupby("terr").km2.transform("size")
    d = d[n >= 5].reset_index(drop=True)
    xy, f = fill.features(d, t[t.people >= 1000])
    _d.update(d=d, xy=xy, f=f, block=pd.factorize((d.lat // 0.25).astype(int).astype(str) + "_" + (d.lon // 0.4).astype(int).astype(str))[0],
              terr=pd.factorize(d.terr)[0], truth=d.households.to_numpy() * fill.PER_HOUSE, km=d.km2.to_numpy(), hyde=fill.hyde1470(d).to_numpy())


def score(way, n, rep, method, guess, known, draws=None):
    """known: areas whose number was given; draws: possible worlds for the whole map"""
    t, b, g = _d["truth"], _d["block"], _d["terr"]
    s = lambda v, k: np.bincount(k, weights=v)  # noqa: E731
    r = dict(way=way, known=n, repeat=rep, method=method, land_known=round(float(_d["km"][known].sum() / _d["km"].sum()), 4),
             total_factor=float(np.exp(abs(np.log(guess.sum() / t.sum())))), wrong_block=fill.wrong(s(t, b), s(guess, b)), wrong_territory=fill.wrong(s(t, g), s(guess, g)))
    u = ~known
    if u.any():
        r["typical_village"] = 100 * float(np.median(np.abs(guess[u] / t[u] - 1)))
    if draws is not None:
        lo, hi = np.percentile(draws[u], [10, 90], axis=1)
        r["villages_in_range"] = 100 * float(np.mean((t[u] >= lo) & (t[u] <= hi)))
        z = np.stack([s(draws[:, j], g) for j in range(draws.shape[1])], 1)
        lo, hi = np.percentile(z, [10, 90], axis=1)
        q = s(t, g)
        open_ = s(u.astype(float), g) > 0.5 * s(np.ones(len(u)), g)
        r["territories_in_range"] = 100 * float(np.mean((q >= lo - 1e-6)[open_] & (q <= hi + 1e-6)[open_]))
        a = draws.sum(0)
        r["total_in_range"] = bool(np.percentile(a, 10) <= t.sum() <= np.percentile(a, 90))
    return r


def neighbours(known, rng, n=200):
    d, t = _d["d"], _d["truth"]
    terr = d.terr.to_numpy()
    m = fill.Field(use_features=False).fit(_d["xy"][known], _d["f"][known], terr[known], (t / _d["km"])[known], d.households.to_numpy()[known], seed=int(rng.integers(1e6)))
    z = np.repeat(t[:, None], n, 1)
    u = ~known
    z[u] = m.draw(_d["xy"][u], _d["f"][u], terr[u], n, rng) * _d["km"][u][:, None]
    mid = np.median(z[u], 1)
    g = t.copy()
    g[u] = mid * np.median(z[u].sum(0)) / mid.sum()
    return g, z


def one(job):
    way, n, rep = job
    rng = np.random.default_rng([1470, n, rep, len(way)])
    d, t, km, hyde, xy = _d["d"], _d["truth"], _d["km"], _d["hyde"], _d["xy"]
    rows = []
    if way == "districts":  # the total of every district is known, nothing inside it
        none = np.zeros(len(t), bool)
        lab = np.zeros(len(t), int) if n == 1 else kmeans2(xy, n, minit="++", seed=int(rng.integers(1e6)))[1]
        lab = np.unique(lab, return_inverse=True)[1]
        tot = np.bincount(lab, weights=t)
        fit = lambda w: w * (tot / np.bincount(lab, weights=w))[lab]  # noqa: E731
        rows.append(score(way, n, rep, "spread evenly", fit(km), none))
        rows.append(score(way, n, rep, "spread like HYDE", fit(hyde + 1e-3 * km), none))
        if n >= 5:  # a smooth surface through the district averages, then every total put right again
            area = np.bincount(lab, weights=km)
            c = np.column_stack([np.bincount(lab, weights=km * xy[:, i]) / area for i in (0, 1)])
            dist = np.hypot(xy[:, None, 0] - c[None, :, 0], xy[:, None, 1] - c[None, :, 1]) if n <= 1000 else None
            w = np.exp(-0.5 * (dist / (0.6 * np.sqrt(area.mean()))) ** 2) + 1e-12
            rows.append(score(way, n, rep, "smoothed", fit(km * np.exp(w @ np.log(tot / area) / w.sum(1))), none))
        return rows
    if way == "villages":
        known = np.zeros(len(t), bool)
        known[rng.choice(len(t), n, replace=False)] = True
    else:
        known = np.isin(_d["terr"], rng.choice(_d["terr"].max() + 1, n, replace=False))
    g, z = neighbours(known, rng)
    rows.append(score(way, n, rep, "neighbours", g, known, z))
    for name, w in (("HYDE, scaled to what is known", hyde), ("same density everywhere", km)):
        g = w * t[known].sum() / w[known].sum()
        g[known] = t[known]
        rows.append(score(way, n, rep, name, g, known))
    return rows


def main(out):
    load(out)
    t, hyde, km = _d["truth"], _d["hyde"], _d["km"]
    none = np.zeros(len(t), bool)
    rows = [score("nothing", 0, 0, "HYDE as it is", hyde, none), score("nothing", 0, 0, "same density everywhere", km * t.sum() / km.sum(), none)]
    jobs = [(w, n, r) for w, ns in (("districts", DISTRICTS), ("villages", VILLAGES), ("territories", TERRITORIES)) for n in ns for r in range(REPEATS)]
    with Pool(2) as pool:
        for i, x in enumerate(pool.imap(one, jobs)):
            rows += x
            if i % 20 == 0:
                print(i, "of", len(jobs), jobs[i], flush=True)
                pd.DataFrame(rows).to_csv(out / "thinned.csv", index=False)
    r = pd.DataFrame(rows)
    r.to_csv(out / "thinned.csv", index=False)
    print(len(t), "villages,", round(km.sum()), "km2 done")
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    main(ap.parse_args().out)
