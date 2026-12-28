"""Group simulation pulled towards evidence.
Units (counties/provinces) are groups. Thousands of possible histories are simulated from broad assumptions.
How the hidden numbers move together with the known ones across these histories is then used to condition
on the known numbers (ensemble smoother, Gaussian in log population)."""
import numpy as np, pandas as pd
from where import HERE
RX = np.array([l.split() for l in open(HERE/'rx.txt').read().strip().splitlines()], float)

def dist_km(c):
    la, lo = np.radians(c['lat'].values), np.radians(c['lon'].values)
    d = np.sin((la[:, None]-la)/2)**2 + np.cos(la[:, None])*np.cos(la)*np.sin((lo[:, None]-lo)/2)**2
    return 12742*np.arcsin(np.sqrt(np.clip(d, 0, 1)))

def growth(x):   # yearly growth as a function of crowding, distilled from the village simulation
    return np.interp(x, RX[:, 0], RX[:, 1])

DEFAULT = dict(L=150., k_nat_slope=(0.08, 0.15), k_nat_rw=0.10, k_unit_slope=0.12, k_unit_rw=0.08, start_sd=1.0,
               x0=(0.85, 0.12), rmax_sd=0.25, mig=(0.0, 0.02), shock_unit_sd=0.35, harvest_sd=0.06)

def simulate(coords, y0, y1, out_years, start_level, shocks=(), drains=(), M=4000, seed=0, p=None, unit_effect=None):
    """shocks: list of (year, mean share lost, sd, unit weights or None); drains: (from, to, mean extra yearly loss, sd)
    returns dict year -> log population (M x n)"""
    p = {**DEFAULT, **(p or {})}
    rng = np.random.default_rng(seed); n = len(coords); D = dist_km(coords)
    C = 0.8*np.exp(-D/p['L'])+0.2*np.eye(n); Lc = np.linalg.cholesky(C+1e-6*np.eye(n)).astype(np.float32)
    field = lambda sd: (rng.standard_normal((M, n), dtype=np.float32) @ Lc.T)*sd
    lN = np.float32(np.asarray(start_level))[None, :] + field(p['start_sd']) + rng.normal(0, .4, (M, 1)).astype(np.float32)
    x0 = np.clip(rng.normal(*p['x0'], (M, 1)) + field(0.06), .3, 1.25)
    lK = lN - np.log(x0)
    slope = rng.normal(*p['k_nat_slope'], (M, 1))/100 + field(p['k_unit_slope'])/100
    rscale = np.exp(rng.normal(0, p['rmax_sd'], (M, 1)))
    mu = rng.uniform(*p['mig'], (M, 1)); W = np.exp(-D/80.)*(1-np.eye(n)); W = (W/W.sum(1, keepdims=True)).astype(np.float32)
    sh = {}
    for (yr, m, sd, w) in shocks:
        s = np.clip(rng.normal(m, sd, (M, 1)), 0.0, 0.85); e = np.exp(field(p['shock_unit_sd']))
        ls = np.log1p(-s)*e
        if w is not None: ls = ls*np.asarray(w)[None, :]
        sh[yr] = sh.get(yr, 0)+np.clip(ls, -2.5, 0)
    dr = [(a, b, np.clip(rng.normal(m, sd, (M, 1)), 0, None)) for (a, b, m, sd) in drains]
    out = {}; z = np.zeros((M, 1)); want = set(out_years); step5 = 5
    for y in range(y0, y1+1):
        if y in want: out[y] = lN.astype(np.float32).copy()
        z = 0.3*z + rng.normal(0, p['harvest_sd'], (M, 1))
        x = np.exp(lN-lK-z); r = growth(x); r = np.where(r > 0, r*rscale, r)
        r = r + mu*((x @ W.T)-x)
        for (a, b, d) in dr:
            if a <= y < b: r = r - d*(1-(y-a)/(b-a))
        lN = lN + r
        if y in sh: lN = lN + sh[y]
        lK = lK + slope
        if (y-y0) % step5 == 0:
            lK = lK + rng.normal(0, p['k_nat_rw']*np.sqrt(step5/100), (M, 1)) + field(p['k_unit_rw']*np.sqrt(step5/100))
    return out

def condition(target, obs, vals, sds, rng, infl=1e-6):
    """target: M x k ensemble to be updated; obs: M x m ensemble of what the known numbers would be; vals, sds: known values"""
    M = len(obs); Y = obs - obs.mean(0); X = target-target.mean(0); R = np.diag(np.asarray(sds)**2)
    S = Y.T@Y/(M-1)+R+infl*np.eye(Y.shape[1]); G = np.linalg.solve(S, (Y.T@X)/(M-1)).T
    pert = np.asarray(vals)[None, :]+rng.normal(0, 1, obs.shape)*np.asarray(sds)[None, :]
    return target + (pert-obs)@G.T, target.mean(0)+(np.asarray(vals)-obs.mean(0))@G.T

def estimate(sim, data, h, known, sd, total=None, known_units=None, seed=0, total_sd=0.02):
    """data: units x years; h hidden year; known years; sd: dict year -> relative error of the numbers
    known_units: indexes whose value in year h is known (patchy evidence)"""
    rng = np.random.default_rng(seed); obs = []; val = []; s = []
    for y in known:
        obs.append(sim[y]); val += list(np.log(data[y].values)); s += [sd[y]]*len(data)
    if known_units is not None and len(known_units):
        obs.append(sim[h][:, known_units]); val += list(np.log(data[h].values[known_units])); s += [sd[h]]*len(known_units)
    if total is not None:
        obs.append(np.log(np.exp(sim[h].astype(float)).sum(1, keepdims=True))); val.append(np.log(total)); s.append(total_sd)
    O = np.concatenate(obs, 1).astype(float); T = sim[h].astype(float)
    ens, mean = condition(T, O, val, s, rng)
    lo, hi = np.percentile(ens, [10, 90], axis=0)
    return np.exp(np.median(ens, 0)), np.exp(lo), np.exp(hi), ens
