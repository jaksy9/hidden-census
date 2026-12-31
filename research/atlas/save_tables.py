"""Writes the tables of README.md from the last run of all.sh full:  python research/atlas/save_tables.py [FOLDER of the run]
England, the Netherlands, Italy, Spain, Sweden and Denmark stay out of the tables by region, because of the rights. Ireland has a table of its own."""
import os, sys
from pathlib import Path
import pandas as pd
os.environ['HIDDEN_CENSUS_MAP'] = 'full'   # these are the tables of the full map, also if the last run was that of the open one
import where

HERE = Path(__file__).resolve().parent
LEFT_OUT = ['England and Wales', 'Netherlands', 'Italy', 'Spain', 'Sweden', 'Denmark', 'Ireland']
FILES = ['atlas_countries', 'atlas_regions_free', 'atlas_regions_ireland_noncommercial', 'atlas_tests', 'atlas_tests_compare', 'atlas_test_regions']

def tables(run):
    a, c, t = pd.read_pickle(run/'atlas.pkl'), pd.read_csv(run/'totals_used.csv'), pd.read_csv(run/'tests_compare.csv')
    a = a.rename(columns={'hyde': 'hyde_people'})[['country', 'region', 'year', 'people', 'low', 'high', 'hyde_people', 'evidence']].copy()
    hyde = a.groupby(['country', 'year']).hyde_people.sum().reset_index()
    n = ['people', 'low', 'high', 'hyde_people']; a[n] = a[n].round(-2).astype(int)
    old = pd.read_csv(HERE/'atlas_countries.csv')[['country', 'year']]   # the rows and their order
    c = c.rename(columns={'group': 'country'}).merge(hyde, on=['country', 'year'])
    c = old.merge(c, on=['country', 'year'], how='left', validate='1:1'); c[n] = c[n].round(-3).astype(int)
    def named(d, f):   # the run has numbers for the prefectures of China; the names are those of the table before (also Seine-et-Marne, misspelt in the run)
        o = pd.read_csv(HERE/f'{f}.csv', keep_default_na=False); d = d.reset_index(drop=True)
        k = d.region.str.split(':', n=1).str[-1]; own = ~d.country.eq('China') & ~k.isin(['all', 'Seien-et-Marne'])
        assert len(o) == len(d) and ((o.country == d.country) & (o.year == d.year) & (~own | (o.region == k))).all(), f'{f}.csv has other rows than the run'
        return d.assign(region=o.region)
    return dict(zip(FILES, [c, named(a[~a.country.isin(LEFT_OUT)], FILES[1]), named(a[a.country == 'Ireland'], FILES[2]),
        t[['country', 'hidden_count', 'our_rule', 'HYDE']].rename(columns={'our_rule': 'our_rule_wrong_percent', 'HYDE': 'HYDE_wrong_percent'}), t, pd.read_csv(run/'tests_regions.csv')]))

if __name__ == '__main__':
    for f, d in tables(Path(sys.argv[1] if len(sys.argv) > 1 else where.B)).items():
        p = HERE/f'{f}.csv'; before = p.read_text(encoding='utf-8'); d.to_csv(p, index=False)
        now = p.read_text(encoding='utf-8'); print(f'{f}.csv: {len(d)} rows, {sum(x != y for x, y in zip(before.splitlines(), now.splitlines()))} of them changed')
