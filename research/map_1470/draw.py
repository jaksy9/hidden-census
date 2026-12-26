"""Step 6: the pictures. Run: python research/map_1470/draw.py --out DIR      (DIR holds the files of make_map.py)"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.colors import LogNorm
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath

ASPECT = 1 / np.cos(np.radians(51.3))
LABELS = {  # town: name on the map, shift in degrees, side
    "Gand": ("Ghent", 0.10, -0.13, "left"), "Bruges": ("Bruges", -0.12, 0.12, "right"), "Anvers": ("Antwerp", 0.12, 0.05, "left"),
    "Bruxelles": ("Brussels", 0.14, -0.10, "left"), "Tournai": ("Tournai", 0.13, 0.09, "left"), "Utrecht": ("Utrecht", 0.13, 0.05, "left"),
    "Amsterdam": ("Amsterdam", 0.12, 0.10, "left"), "Liège": ("Liège", 0.12, -0.10, "left"), "Saint-Omer": ("Saint-Omer", -0.05, 0.16, "left"),
    "Arras": ("Arras", 0.12, -0.10, "left"), "Groningen": ("Groningen", -0.05, 0.16, "right"),
}


def patch(g):
    parts = [x for x in shapely.get_parts(g) if x.geom_type == "Polygon"]
    v, c = [], []
    for q in parts:
        for ring in (q.exterior, *q.interiors):
            xy = np.asarray(ring.coords)[:, :2]
            v.append(xy)
            c.append(np.r_[MPath.MOVETO, np.full(len(xy) - 2, MPath.LINETO), MPath.CLOSEPOLY])
    return PathPatch(MPath(np.concatenate(v), np.concatenate(c))) if v else None


def base(ax, patches, val, cmap, norm, lines):
    pc = PatchCollection(patches, cmap=cmap, norm=norm, linewidths=0.15)
    pc.set_array(val)
    pc.set_edgecolor("face")
    pc.set_rasterized(True)
    ax.add_collection(pc)
    ax.add_collection(LineCollection(lines, colors="#444444", linewidths=0.5))
    ax.set_aspect(ASPECT)
    ax.set_xlim(1.35, 7.3)
    ax.set_ylim(49.05, 53.65)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return pc


def maps(a, t):
    keep = [patch(shapely.simplify(g, 0.004)) for g in a.geom]
    ok = np.array([k is not None for k in keep])
    b, patches = a[ok], [k for k in keep if k is not None]
    lines = []
    for h in b.home.unique():
        u = shapely.simplify(shapely.union_all(shapely.buffer(b.geom[b.home == h].to_numpy(), 0.004)).buffer(-0.004), 0.008)
        for q in shapely.get_parts(u):
            if q.area > 0.002:
                lines.append(np.asarray(q.exterior.coords)[:, :2])
    fig, ax = plt.subplots(1, 3, figsize=(12, 6.0))
    dens = LogNorm(2, 200)
    cm = plt.get_cmap("YlGnBu").copy()
    p1 = base(ax[0], patches, np.clip(b.people / b.km2, 2, 200).to_numpy(), cm, dens, lines)
    base(ax[1], patches, np.clip(b.hyde / b.km2, 2, 200).to_numpy(), cm, dens, lines)
    sure = np.sqrt(b.high / np.maximum(b.low, 1e-9))
    p3 = base(ax[2], patches, np.clip(sure, 1.1, 4).to_numpy(), "OrRd", LogNorm(1.1, 4), lines)
    size = a[a.town >= 0].groupby("town_name").people.max()  # where a list has the town itself, our number
    town = t.assign(people=[size.get(n, p) for n, p in zip(t.town, t.people)])
    town = town[town.people >= 5000]
    ax[0].scatter(town.lon, town.lat, s=town.people / 170, facecolor="#D1495B", edgecolor="white", linewidth=0.6, alpha=0.9, zorder=5)
    for k, (name, dx, dy, side) in LABELS.items():
        r = t[t.town == k].iloc[0]
        ax[0].annotate(name, (r.lon, r.lat), (r.lon + dx, r.lat + dy), ha=side, va="center", zorder=6, fontsize=plt.rcParams["legend.fontsize"],
                       path_effects=[__import__("matplotlib.patheffects", fromlist=["x"]).withStroke(linewidth=2.2, foreground="white")])
    for s in (5000, 50000):
        ax[0].scatter([], [], s=s / 170, facecolor="#D1495B", edgecolor="white", linewidth=0.6, label=f"town of {s // 1000}k")
    ax[0].legend(loc="upper left", bbox_to_anchor=(-0.02, 0.98), handletextpad=0.6, labelspacing=0.9)
    ax[0].set_title("Our map, around 1470")
    ax[1].set_title("HYDE 3.5, same places, same year")
    ax[2].set_title("How sure our map is")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.17, wspace=0.03)
    c1, c2 = fig.add_axes([0.12, 0.115, 0.42, 0.022]), fig.add_axes([0.71, 0.115, 0.24, 0.022])
    x = fig.colorbar(p1, cax=c1, orientation="horizontal", ticks=[2, 5, 10, 20, 50, 100, 200])
    x.ax.set_xticklabels(["2 or less", "5", "10", "20", "50", "100", "200 or more"])
    x.set_label("People per km²")
    y = fig.colorbar(p3, cax=c2, orientation="horizontal", ticks=[1.1, 1.5, 2, 3, 4])
    y.ax.set_xticklabels(["×1.1", "×1.5", "×2", "×3", "×4"])
    y.set_label("80 % sure: the truth is within this factor")
    for z in (x, y):
        z.outline.set_visible(False)
        z.ax.minorticks_off()
    return fig


def territories(o):
    o = o[o.code != "all"].sort_values("people").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.2, 6.4))
    y = np.arange(len(o))
    ax.hlines(y, o.low, o.high, color="#1B6CA8", linewidth=5, alpha=0.35, label="our 80 % range")
    ax.plot(o.people, y, "o", color="#1B6CA8", markersize=6, label="our map")
    ax.plot(o.hyde, y, "D", markerfacecolor="white", markeredgecolor="#C2571A", markeredgewidth=1.5, markersize=5.5, label="HYDE 3.5")
    ax.set_xscale("log")
    ax.set_xticks([20e3, 50e3, 100e3, 200e3, 500e3, 1e6])
    ax.set_xticklabels(["20k", "50k", "100k", "200k", "500k", "1M"])
    ax.minorticks_off()
    ax.set_xlim(15e3, 1.0e6)
    ax.set_ylim(-0.8, len(o) - 0.2)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{n} ({round(100 * c)} %)" for n, c in zip(o.territory, o.counted)])
    ax.set_xlabel("People around 1470")
    out = int(((o.hyde < o.low) | (o.hyde > o.high)).sum())
    ax.set_title(f"HYDE lies outside our range in {out} of {len(o)} territories")
    ax.grid(axis="x", color="#DDDDDD", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right")
    return fig


def thinning(r):
    hyde = r[r.method == "HYDE as it is"].wrong_block.iloc[0]
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.9), sharey=True, gridspec_kw=dict(width_ratios=[1.6, 1], wspace=0.06))

    def line(a, way, method, x, color, marker, dash, label):
        g = r[(r.way == way) & (r.method == method)].groupby("known")
        m, k = g.wrong_block.mean(), g[x].mean() if x != "known" else None
        xs = m.index.to_numpy() if k is None else 100 * k.to_numpy()
        a.fill_between(xs, g.wrong_block.min(), g.wrong_block.max(), color=color, alpha=0.15, linewidth=0)
        a.plot(xs, m, dash, color=color, marker=marker, markersize=6, linewidth=1.8, label=label)

    line(ax[0], "districts", "spread evenly", "known", "#1B6CA8", "o", "-", "totals of districts")
    line(ax[0], "villages", "neighbours", "known", "#C2571A", "s", "--", "single villages")
    line(ax[1], "territories", "neighbours", "land_known", "#3E7D4F", "^", "-", "whole territories")
    for a in ax:
        a.axhline(hyde, color="#555555", linewidth=1.2, linestyle=":")
        a.set_ylim(0, 26)
        a.grid(axis="y", color="#DDDDDD", linewidth=0.6)
        a.set_axisbelow(True)
    ax[0].text(2600, hyde + 0.3, "HYDE", color="#555555", va="bottom", ha="right", fontsize=plt.rcParams["legend.fontsize"])
    ax[0].set_xscale("log")
    ax[0].set_xticks([1, 10, 100, 1000])
    ax[0].set_xticklabels(["1", "10", "100", "1,000"])
    ax[0].minorticks_off()
    ax[0].set_xlabel("Counts that are left")
    ax[1].set_xlabel("Land with full lists (%)")
    ax[1].set_xlim(0, 80)
    ax[0].set_ylabel("People in the wrong 28 km block (%)")
    ax[0].set_title("Counts spread over the whole region")
    ax[1].set_title("Lists for a few territories only")
    ax[0].legend(loc="lower left")
    ax[1].legend(loc="lower left")
    return fig


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    d = ap.parse_args().out
    A, T = pd.read_pickle(d / "map_1470.pkl"), pd.read_pickle(d / "towns.pkl")
    maps(A, T).savefig(d / "map_1470.png", dpi=200)
    territories(pd.read_csv(d / "territories_1470.csv", keep_default_na=False)).savefig(d / "territories_1470.png", dpi=200)
    if (d / "thinned.csv").exists():
        thinning(pd.read_csv(d / "thinned.csv")).savefig(d / "thinned.png", dpi=200, bbox_inches="tight")
