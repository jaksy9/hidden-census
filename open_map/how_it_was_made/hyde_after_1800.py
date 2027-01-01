"""HYDE 3.5 after 1800, added up in our regions: the last five columns of hyde.csv. HYDE only stands beside the map, no number after 1800 comes from it.

    python open_map/how_it_was_made/hyde_after_1800.py FOLDER CELLS

FOLDER: 1800AD_pop.zip, 1850AD_pop.zip, 1900AD_pop.zip, 1950AD_pop.zip, 2000AD_pop.zip and 2020AD_pop.zip from https://public.yoda.uu.nl/geo/UU01/F45D44.html, not unpacked.
CELLS: cells4.pkl, the list that says which cell of HYDE belongs to which region. The run of the open map writes it (research/atlas/all.sh). It holds the old borders of China, which may not be passed on, only the sums inside them.
The year 1800 is added up again as a check: it must give the column that is there already."""
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

MAP = Path(__file__).resolve().parents[1]
YEARS = [1850, 1900, 1950, 2000, 2020]
NAMES = {"Sjaælland": "Sjælland", "Orebro": "Örebro", "Aoste": "Aosta", "Turin": "Torino", "Laoighis": "Laois", "Barletta-Andria Trani": "Barletta-Andria-Trani", "Bozen": "Bolzano", "Crotene": "Crotone", "Sankt Gallen": "St. Gallen",
         "Lucerne": "Luzern", "Severno-Backi": "Severno-Bački", "Južno-Backi": "Južno-Bački", "Zapadno-Backi": "Zapadno-Bački"}      # as in export_open.py


def grid(folder: Path, y: int) -> np.ndarray:
    with zipfile.ZipFile(folder / f"{y}AD_pop.zip") as z:
        b = z.read(f"popc_{y}AD.asc")
    g = pd.read_csv(io.BytesIO(b), sep=r"\s+", skiprows=6, header=None, dtype=float).values
    assert g.shape == (2160, 4320), g.shape
    return np.maximum(g, 0)


if __name__ == "__main__":
    folder, h, c = Path(sys.argv[1]), pd.read_csv(MAP / "hyde.csv"), pd.read_pickle(sys.argv[2])
    of = c.base.map({b: "CHN:" + b[4:] if b[:4] in ("CNP:", "CNO:") else b[:4] + NAMES.get(b[4:], b[4:]) for b in c.base.unique()}).values
    for y in [1800, *YEARS]:
        g = grid(folder, y)
        s = pd.Series(g[c.row.values, c.col.values]).groupby(of).sum().reindex(h.region_id).round(1)
        if y == 1800:
            assert np.allclose(s, h["1800"], atol=.11, equal_nan=True), "1800 does not give the column that is there"
            print("1800 gives the same column again")
            continue
        h[str(y)] = s.values
        print(y, f"{s.sum():,.0f} people in our regions, {g.sum():,.0f} in the world")
    h.to_csv(MAP / "hyde.csv", index=False)
