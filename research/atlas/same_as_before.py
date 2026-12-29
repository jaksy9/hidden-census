"""Is the map that was just worked out the same as the one before? Compares every column of the map and stops with an error from 0.001 % difference.
The other tables are not compared.
The map before: the private copy that get_private_files.py put into before/. For the open map also open_map/estimates.csv.
Also an error: an empty number, a row that is missing, new or there twice, or any other difference in a column of words."""
import sys, pandas as pd
from where import B, OPEN, REPO, WORK
LIMIT = .001   # percent; another version of numpy changes the numbers by about 0.000003 %

def faults(new, old, keys, numbers, what, whole=False):
    """prints the largest difference of every column and gives back a list of what is wrong.
    whole=True: the tables hold whole people, so one person more or less is rounding. It is counted and printed, but it is not a fault"""
    wrong = [f'{name} table: {text}' for name, t in (('new', new), ('old', old)) for bad, text in
             ((not len(t), 'empty'), (t.isna().any().any(), 'has empty cells'), (t.duplicated(keys).any(), 'has a row twice')) if bad]
    if set(new.columns) != set(old.columns): wrong.append(f'other columns: {sorted(set(new.columns) ^ set(old.columns))}')
    if not wrong:
        m = new.merge(old, on=keys, suffixes=('', '_old'), how='outer', indicator=True); alone = int((m._merge != 'both').sum()); m = m[m._merge == 'both']
        if alone: wrong.append(f'{alone} rows are in one table only')
        print(f'{what}: {len(m)} rows in both tables')
        for c in [c for c in new.columns if c not in keys]:
            if c not in numbers:
                other = int((m[c] != m[c+'_old']).sum()); print(f'  {c}: {other} rows differ')
                if other: wrong.append(f'{c}: {other} rows differ')
                continue
            d = (m[c]-m[c+'_old']).abs(); one = (d == 1) & whole; p = (100*d/m[c+'_old'].abs().clip(lower=1e-9)).mask(one, 0).max()
            print(f'  {c}: largest difference {p:.2g} %' + (f', and {int(one.sum())} numbers with one person more or less (rounding, the largest is {int(m[c+"_old"][one].max())})' if one.any() else ''))
            if not p < LIMIT:
                where = sorted(m.country[(100*d/m[c+'_old'].abs().clip(lower=1e-9)).mask(one, 0) >= LIMIT].unique()) if 'country' in m else []
                wrong.append(f'{c}: {p:.2g} % different, the limit is {LIMIT:g} %'+(f'. It differs in {", ".join(where)}' if where else ''))
    return [f'{what}: {w}' for w in wrong]

if __name__ == '__main__':
    wrong = faults(pd.read_pickle(B+'atlas.pkl'), pd.read_pickle(WORK+'before/'+('open/' if OPEN else 'build/')+'atlas.pkl'),
                   ['country', 'region', 'year'], ['people', 'low', 'high', 'hyde', 'land'], 'the map before')
    if OPEN:
        wrong += faults(*(pd.read_csv(f, keep_default_na=False) for f in (B+'export/estimates.csv', REPO+'open_map/estimates.csv')),
                        ['region_id', 'year'], ['people', 'low', 'high', 'hyde_people'], 'open_map/estimates.csv', whole=True)
    print('\n'.join(['NOT THE SAME', *wrong]) if wrong else f'SAME, less than {LIMIT:g} % different'); sys.exit(1 if wrong else 0)
