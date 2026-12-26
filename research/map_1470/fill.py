"""Step 2: how to fill land without a count. Hides one whole territory at a time, fills it, and compares with the real count.

Run: python research/map_1470/fill.py --out DIR      (DIR holds the files of evidence.py)
Writes hidden_territories.csv: one row per hidden territory and method.
"""
import argparse
import os
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
import pandas as pd
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.optimize import minimize

PER_HOUSE = 5.0  # people per household in the countryside
KM = 111.2
NAMES = {
    "AM": "Amiens and Ponthieu", "AR": "Artois", "BG": "Boulogne", "BR": "Brabant with Mechelen", "FL": "Flanders", "FS": "Friesland",
    "GE": "Guelders", "HA": "Hainaut", "HO": "Holland", "ZE": "Zeeland", "LG": "Liège", "LM": "Limburg", "LU": "Luxembourg",
    "NA": "Namur", "OV": "Overijssel", "UT": "Utrecht", "VE": "Vermandois", "DR": "Drenthe", "GR": "Groningen", "CA": "Cambrai",
    "TO": "Tournai",
}


def size(km2):
    """How large the villages here are, as a log. A list can count a whole district in one row: then its typical village."""
    k = np.maximum(np.asarray(km2, float), 0.05)
    return float(np.average(np.log(k), weights=k))


def rural(e, t, p):
    """Counted areas without any town, however small, one row each: where the methods learn and are tested."""
    e = e.copy()
    e["town_people"] = np.bincount(t.row[t.row >= 0], weights=t.people[t.row >= 0], minlength=len(e))
    w = [p.KM2[q].to_numpy() + 1e-6 for q in e.places]
    for c in ("lat", "lon", "sand", "marsh", "wood", "heath", "water"):
        e[c] = [np.average(p[c][q], weights=k) for q, k in zip(e.places, w)]
    for c in ("r1400", "r1500a", "r1500b"):
        e[c] = [p[c][q].sum() for q in e.places]
    e["size"] = [size(p.KM2[q]) for q in e.places]
    e = e[(e.town_people == 0) & (e.list != "FL1469b") & (e.households > 0) & (e.km2 > 0.2)].reset_index(drop=True)
    e["terr"] = e.terr.replace({"PO": "AM", "ST": "LU"})
    for a in ("LM", "GE", "LU"):
        e.loc[e.list.str.startswith(a), "terr"] = a
    small = e.groupby("terr").km2.transform("size") < 10
    e.loc[small & ~e.list.str.startswith("OV"), "terr"] = e.list.str[:2]
    return e


def features(d, t):
    """What a method may know about any place: land type, HYDE, distance to the towns, and its size. No counts."""
    x, y = d.lon * KM * np.cos(np.radians(51)), d.lat * KM
    tx, ty = t.lon * KM * np.cos(np.radians(51)), t.lat * KM
    dist = np.hypot(x.to_numpy()[:, None] - tx.to_numpy(), y.to_numpy()[:, None] - ty.to_numpy())
    pull = np.log((t.people.to_numpy() / (dist + 5) ** 1).sum(1))  # many large towns nearby
    near = np.log((t.people.to_numpy() / (dist + 5) ** 2).sum(1))
    hyde = np.log(hyde1470(d) / d.km2 + 1.0)
    f = np.column_stack([d.sand, d.marsh, d.wood, d.heath, d.water, pull, near, hyde, d["size"]])
    return np.column_stack([x, y]), f


def hyde1470(d, tag="a"):
    return 0.3 * d.r1400 + 0.7 * d["r1500" + tag]


class Field:
    """Log density = size of the place + a smooth pattern in space + one offset per territory + noise (+ land and towns).

    The size matters: places with much land are thinner. Without it every filled total comes out 10 to 20 % too high."""

    def __init__(self, use_features=True, use_space=True):
        self.use_features, self.use_space = use_features, use_space

    def k(self, a, b, ta, tb, th):
        s1, l1, s2, l2, st, _ = np.exp(th)
        d = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1])
        m = lambda r: (1 + np.sqrt(3) * r) * np.exp(-np.sqrt(3) * r)  # noqa: E731
        out = st**2 * (ta[:, None] == tb[None, :]) + 1.0  # the 1.0 is the unknown overall level
        if self.use_space:
            out = out + s1**2 * m(d / l1) + s2**2 * m(d / l2)
        return out

    def lin(self, f, g):
        c = slice(None) if self.use_features else slice(-1, None)
        return 0.25 * f[:, c] @ g[:, c].T

    def noise(self, hh, th):
        return np.exp(th[5]) ** 2 + 1 / np.maximum(hh, 1)

    def scale(self, f):
        return np.clip((f - self.m) / self.s, -3, 3)  # land unlike anything counted must not run off to infinity

    def fit(self, xy, f, terr, dens, hh, seed=0):
        self.m, self.s = f.mean(0), f.std(0) + 1e-9
        f = self.scale(f)
        self.y0 = np.log(dens).mean()
        y = np.log(dens) - self.y0
        i = np.random.default_rng(seed).permutation(len(y))[:800]

        def loss(th):
            c = self.k(xy[i], xy[i], terr[i], terr[i], th) + self.lin(f[i], f[i])
            c[np.diag_indices_from(c)] += self.noise(hh[i], th)
            try:
                L = np.linalg.cholesky(c)
            except np.linalg.LinAlgError:
                return 1e9
            a = solve_triangular(L, y[i], lower=True)
            prior = 0.5 * np.sum(((th - TH0) / 1.0) ** 2)
            return 0.5 * a @ a + np.log(np.diag(L)).sum() + prior

        self.th = minimize(loss, TH0, method="Nelder-Mead", options=dict(maxiter=120, xatol=0.03, fatol=0.1)).x
        c = self.k(xy, xy, terr, terr, self.th) + self.lin(f, f)
        c[np.diag_indices_from(c)] += self.noise(hh, self.th)
        self.c, self.xy, self.f, self.terr, self.y = cho_factor(c, lower=True, overwrite_a=True), xy, f, terr, y
        self.a = cho_solve(self.c, y)
        return self

    def draw(self, xy, f, terr, n, rng):
        """n possible countrysides for these places, as density"""
        f = self.scale(f)
        ks = self.k(xy, self.xy, terr, self.terr, self.th) + self.lin(f, self.f)
        mu = ks @ self.a
        v = solve_triangular(self.c[0], ks.T, lower=True)
        c = self.k(xy, xy, terr, terr, self.th) + self.lin(f, f) - v.T @ v
        L = np.linalg.cholesky(c + 1e-6 * np.eye(len(c)))
        z = mu[:, None] + L @ rng.standard_normal((len(mu), n)) + np.exp(self.th[5]) * rng.standard_normal((len(mu), n))
        return np.exp(z + self.y0)


TH0 = np.log([0.35, 12.0, 0.5, 70.0, 0.3, 0.4])


def wrong(t, q):
    return float(np.abs(t / t.sum() - q / q.sum()).sum() / 2 * 100)


def score(d, name, people, draws=None):
    truth = d.households.to_numpy() * PER_HOUSE
    b = (d.lat // 0.25).astype(int).astype(str) + "_" + (d.lon // 0.4).astype(int).astype(str)
    g = pd.DataFrame({"b": b.to_numpy(), "t": truth, "q": np.asarray(people)}).groupby("b")[["t", "q"]].sum()
    r = dict(method=name, people_counted=round(truth.sum()), people_guessed=round(float(np.sum(people))),
             total_off=round(100 * (np.sum(people) / truth.sum() - 1), 1), wrong_place=round(wrong(g.t, g.q), 1),
             typical_miss=round(100 * float(np.median(np.abs(np.asarray(people) / truth - 1))), 1))
    if draws is not None:
        lo, hi = np.percentile(draws, [10, 90], axis=1)
        s = draws.sum(0)
        r.update(low=round(np.percentile(s, 10)), high=round(np.percentile(s, 90)), areas_in_range=round(100 * float(np.mean((truth >= lo) & (truth <= hi))), 1))
        r["total_in_range"] = bool(r["low"] <= truth.sum() <= r["high"])
    return r


def one(job):
    g, d, xy, f = job
    terr, km, hh = d.terr.to_numpy(), d.km2.to_numpy(), d.households.to_numpy()
    dens, te, rows, rng = hh * PER_HOUSE / km, terr == g, [], np.random.default_rng(1470)
    a, b = d[~te], d[te]

    def add(*z):
        rows.append(dict(territory=NAMES[g], areas=int(te.sum()), km2=round(b.km2.sum()), **score(b, *z)))

    add("same density everywhere", a.households.sum() * PER_HOUSE / a.km2.sum() * b.km2)
    add("HYDE as it is", hyde1470(b, "a"))
    add("HYDE as it is, spread like its map of 1600", hyde1470(b, "b"))
    add("HYDE, scaled to the other territories", hyde1470(b) * (a.households.sum() * PER_HOUSE / hyde1470(a).sum()))
    for name, m in (("neighbours", Field(False, True)), ("land, towns and HYDE", Field(True, False)), ("neighbours + land, towns and HYDE", Field(True, True))):
        m.fit(xy[~te], f[~te], terr[~te], dens[~te], hh[~te])
        z = m.draw(xy[te], f[te], terr[te], 400, rng) * km[te][:, None]
        mid = np.median(z, 1)
        add(name, mid * np.median(z.sum(0)) / mid.sum(), z)
    print(g, "done", flush=True)
    return rows


def main(out):
    p, e, t = (pd.read_pickle(out / f"{n}.pkl") for n in ("places", "evidence", "towns"))
    d = rural(e, t, p)
    xy, f = features(d, t[t.people >= 1000])
    n = d.groupby("terr").km2.transform("size")
    with Pool(2) as pool:
        r = pd.DataFrame([x for rows in pool.imap(one, [(g, d, xy, f) for g in pd.unique(d.terr[n >= 5])]) for x in rows])
    r.to_csv(out / "hidden_territories.csv", index=False)
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    R = main(ap.parse_args().out)
    R["total_miss"] = R.total_off.abs()
    print(R.groupby("method", sort=False)[["total_miss", "wrong_place", "typical_miss", "areas_in_range"]].median().round(1).to_string())
