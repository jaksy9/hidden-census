"""Trial for the plan in docs/plan-hyde-format.md: can the open map stand in HYDE's own files? Writes nothing into the repository.

    python research/hyde_format/trial.py FOLDER [OUT]

FOLDER: 1000AD_pop.zip, 1300AD_pop.zip, 1400AD_pop.zip, 1600AD_pop.zip, 1700AD_pop.zip, 1800AD_pop.zip and general_files.zip of HYDE 3.5, not unpacked,
from https://public.yoda.uu.nl/geo/UU01/F45D44.html. OUT: a folder for our 1600AD_pop.zip, to see its size and to read it with other programs. Needs scipy."""
import sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from scipy.ndimage import distance_transform_edt, label, maximum, minimum_filter

MAP = Path(__file__).resolve().parents[2]/'open_map'
YEARS = (1000, 1300, 1400, 1600, 1700, 1800)
EAST_ASIA = ['China', 'Japan', 'Korea', 'Manchuria and Inner Mongolia', 'Mongolia', 'Xinjiang, Tibet and Qinghai']
HEAD = 'ncols 4320\nnrows 2160\nxllcorner -180.0\nyllcorner -90.0\ncellsize 0.0833333\nNODATA_value -9999.0\n'
RIM = 5   # cells. With 3, parts of Orkney and of Åland stay out; with 6 Jersey would come in and with 9 the Isle of Man, which are not on our map


def asc(f, member):
    b = zipfile.ZipFile(f).read(member); p = 0
    for _ in range(6): p = b.index(b'\n', p)+1
    return np.fromstring(b[p:].decode(), sep=' ').reshape(2160, 4320)


def main(folder, out=None):
    folder = Path(folder); t = lambda n: pd.read_csv(MAP/n, keep_default_na=False, na_values=[''])
    reg, est = t('regions.csv'), t('estimates.csv'); ids = list(reg.region_id[~reg.country.isin(EAST_ASIA)]); ix = {r: i for i, r in enumerate(ids)}; n = len(ids)
    g = np.full((2160, 4320), -1)
    for r in t('cells.csv.gz').itertuples(): g[r.row, r.first_col:r.last_col+1] = ix.get(r.region_id, -1)
    land = asc(folder/'general_files.zip', 'general_files/maxln_cr.asc'); H = {y: asc(folder/f'{y}AD_pop.zip', f'popc_{y}AD.asc') for y in YEARS}
    sea = H[1800] == -9999; print('same land and sea in all six years:', all(np.array_equal(h == -9999, sea) for h in H.values()))
    print(n, 'regions of Europe on', (g >= 0).sum(), 'cells,', ((g >= 0) & sea).sum(), 'of them sea in HYDE'); g[sea] = -1
    none = np.bincount(g[g >= 0], minlength=n) == 0; print('only sea in HYDE:', {ids[i]: int(est.people[(est.region_id == ids[i]) & (est.year == 1800)].iloc[0]) for i in np.where(none)[0]}, '(people in 1800)')
    # land of HYDE in no region: a piece that lies along our regions everywhere is a coast or a gap between them and goes to the nearest region. A piece that goes on beyond the edge of our map stays HYDE's
    own = g >= 0; free = ~own & ~sea; d, (i, j) = distance_transform_edt(~own, return_indices=True); piece, k = label(free, np.ones((3, 3))); rim = free & (maximum(d, piece, np.arange(k+1))[piece] <= RIM); g[rim] = g[i[rim], j[rim]]
    left = free & ~rim; near = left & (d <= RIM); print('cells of HYDE in no region, given to the nearest one:', rim.sum(), '- as near, but part of land beyond our map, so left to HYDE:', near.sum(), f'with {np.maximum(H[1800], 0)[near].sum()/1e6:.2f} million people in 1800')
    print('cells given that touch land left to HYDE:', (rim & (minimum_filter(np.where(left, 0, 1), 3) == 0)).sum()); m = g >= 0; f = g[m]; S = lambda v: np.bincount(f, v, n)
    lived = land[m]*(H[1800][m] > 0); lived = np.where((S(lived) == 0)[f], land[m], lived); km2 = S(lived); w = np.clip(.2+.6*(np.log10(np.maximum(km2, 1))-4), .1, .8)[f]   # the rule of research/atlas/grid.py
    even = lived/np.maximum(km2[f], 1e-9); rows = []
    for y in YEARS:
        h = np.maximum(H[y], 0); hs = S(h[m])[f]; s = np.where(hs > 0, (1-w)*even+w*h[m]/np.maximum(hs, 1e-9), even); e = est[est.year == y].set_index('region_id').reindex(ids); miss = []
        for c in ('people', 'low', 'high'):
            v = np.round(s*e[c].values[f], 3); k = ~none & (e[c].values > 0); miss.append(100*np.abs(S(v)[k]/e[c].values[k]-1).max())
            if c == 'people': o = v
        a, b = h[m], o; rows.append((y, h[own].sum()/1e6, a.sum()/1e6, b.sum()/1e6, 50*np.abs(a/a.sum()-b/b.sum()).sum(), *miss))
        if y == 1600 and out:
            x = H[y].copy(); x[m] = o; p = Path(out)/f'{y}AD_pop.zip'
            with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED) as z: z.writestr(f'popc_{y}AD.asc', HEAD+'\n'.join(' '.join(map(repr, r)) for r in x.tolist())+'\n')
            q = asc(p, f'popc_{y}AD.asc'); new = q != H[y]; print(f'{p.name}: {p.stat().st_size/1e6:.1f} MB, read again from the file: {new.sum()} cells differ from HYDE, {(new & own).sum()} in our regions, {(new & rim).sum()} given to them, {(new & ~own & ~rim).sum()} elsewhere')
    print(pd.DataFrame(rows, columns=['year', 'HYDE in our regions, million', 'with the cells given', 'ours, million', '% of people in another cell', 'largest miss of a region, %', 'the same, low', 'the same, high']).round(3).to_string(index=False))


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3): raise SystemExit(__doc__)
    main(*sys.argv[1:])
