"""Is the map that was just worked out the same as the one before? Compares every number and stops with an error from 1 % difference.
The map before: the private copy that get_private_files.py put into before/. For the open map also open_map/estimates.csv."""
import sys, numpy as np, pandas as pd
from where import B, OPEN, REPO, WORK
C, LIMIT = ['people', 'low', 'high'], 1.
def largest(new, old, keys, what, whole=0):
    "largest difference in percent. whole=1: the table holds whole people, so one person more or less is rounding"
    m = new.merge(old, on=keys, suffixes=('', '_old'), how='outer', indicator=True); alone = int((m._merge != 'both').sum()); m = m[m._merge == 'both']
    d = pd.DataFrame({c: 100*((m[c]-m[c+'_old']).abs()-whole).clip(lower=0)/m[c+'_old'].clip(lower=1e-9) for c in C})
    print(f'{what}: {len(m)} rows, {alone} on one side only; largest difference in %', {c: float(f'{d[c].max():.2g}') for c in C}, f'; same evidence in {100*(m.evidence == m.evidence_old).mean():.1f} %')
    return np.inf if alone or not len(m) else d.max().max()
K = ['country', 'region', 'year']; worst = [largest(pd.read_pickle(B+'atlas.pkl')[K+C+['evidence']], pd.read_pickle(WORK+'before/'+('open/' if OPEN else 'build/')+'atlas.pkl')[K+C+['evidence']], K, 'the map before')]
if OPEN:
    K = ['region_id', 'year']; E = [pd.read_csv(f, keep_default_na=False)[K+C+['evidence']] for f in (B+'export/estimates.csv', REPO+'open_map/estimates.csv')]
    worst.append(largest(*E, K, 'open_map/estimates.csv', whole=1))
same = max(worst) < LIMIT
print('SAME, less than 1 % different' if same else 'NOT THE SAME'); sys.exit(0 if same else 1)
