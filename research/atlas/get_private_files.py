"""Fetches the files behind the full map that may not be passed on, and puts each where the scripts look for it (where.py).

    python research/atlas/get_private_files.py NAME [COMMIT]      # NAME of the private data set on Hugging Face; without COMMIT the newest

All files are of the same commit of the data set. It is written to commit.txt in the work folder, and all.sh prints it beside the result.

The results of the last run of the map go to before/, apart from the inputs, so that same_as_before.py can compare and no script of the map can read them by mistake.
Two old results go to first_night/out/, because scripts in research/experiments start from them: tune_england.json and england_total.csv."""
import shutil, sys, zipfile
from pathlib import Path
import numpy as np
from huggingface_hub import HfApi, hf_hub_download
from where import WORK

P = 'for the Project/'
ZIPS = {   # archive: {file or folder inside: place in the work folder}
    P+'2 full map, list of cells.zip': {'atlas/C.pkl': 'atlas/C.pkl'},
    P+'5 HYDE 3.5 as arrays, part 1.zip': {'data/hyde35/': 'data/hyde35/'},
    P+'5 HYDE 3.5 as arrays, part 2.zip': {'data/hyde35/': 'data/hyde35/'},
    P+'6 China, borders as cells (private).zip': {'bridge/ground.npz': 'bridge/ground.npz'},
    P+'7 England, Denmark, borders, simulation.zip': {'england/work/': 'england/work/', 'data/': 'data/', 'atlas/src/': 'atlas/src/'},
    P+'8 private tables (do not pass on).zip': {'data/local/': 'data/local/'},
    P+'1 full map, small files.zip': {'atlas/build/hungary1495.txt': 'atlas/src/hungary1495.txt', 'atlas/build/hungary1495_km2.txt': 'atlas/src/hungary1495_km2.txt',
        **{f'atlas/build/{f}': f'before/build/{f}' for f in ('atlas.pkl', 'counts.csv', 'parts.csv', 'totals.csv', 'tests.csv', 'tests_compare.csv', 'range_fit.pkl')}},
    P+'4 open map, work files.zip': {'atlas/open/china_open.csv': 'atlas/src/china_open.csv',
        **{f'atlas/open/{f}': f'before/open/{f}' for f in ('atlas.pkl', 'counts.csv', 'parts.csv', 'tests.csv', 'tests_compare.csv', 'range_fit.pkl')}},
    'tables/Web pages read for the atlas.zip': {f'Austria - {l}.html': f'atlas/src/at_{l}.html' for l in ('steiermark', 'kaernten', 'salzburg', 'tirol', 'vorarlberg', 'burgenland')},
    'tables/Wikipedia pages read for the atlas.zip': {'wiki/': 'atlas/wiki/'},
    'archive/past-populations.zip': {'past-populations/data/': 'first_night/data/', 'past-populations/results/tune_england.json': 'first_night/out/tune_england.json', 'past-populations/results/england_total.csv': 'first_night/out/england_total.csv'},
}
HYDE = {f'maps/HYDE 3.5/{y}AD_pop.zip': (f'popc_{y}AD.asc', f'data/hyde35/popc_{y}.npz') for y in (1100, 1200, 1500, 1720, 1750, 1780)}   # as HYDE gives them; the other years are arrays already


def main(name, commit=None):
    commit = HfApi().dataset_info(name, revision=commit).sha   # before the first download, because other work may save there at the same time
    Path(WORK, 'commit.txt').unlink(missing_ok=True)
    get = lambda f: hf_hub_download(name, f, repo_type='dataset', revision=commit)
    def put(source, place):
        t = Path(WORK, place); t.parent.mkdir(parents=True, exist_ok=True)
        with open(t, 'wb') as o: shutil.copyfileobj(source, o)
    n = 0
    for z, want in ZIPS.items():
        with zipfile.ZipFile(get(z)) as a:
            files = [f for f in a.namelist() if not f.endswith('/')]
            for inside, place in want.items():
                hit = [f for f in files if (f.startswith(inside) if inside.endswith('/') else f == inside)]
                if not hit: raise SystemExit(f'{z}: {inside} is missing')
                for f in hit:
                    with a.open(f) as s: put(s, place+f[len(inside):] if inside.endswith('/') else place)
                n += len(hit)
    for z, (inside, place) in HYDE.items():
        with zipfile.ZipFile(get(z)) as a: head, body = a.read(inside).split(b'NODATA_value -9999.0\n')
        assert head.split()[:4] == [b'ncols', b'4320', b'nrows', b'2160'], z
        g = np.array(body.split(), dtype='float32').reshape(2160, 4320); g[g < 0] = 0   # the sea is 0 in the arrays of the other years too
        np.savez_compressed(Path(WORK, place), g=g)
    Path(WORK, 'commit.txt').write_text(commit+'\n')
    print(n+len(HYDE), 'files in', WORK, 'from commit', commit)


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3): raise SystemExit(__doc__)
    main(*sys.argv[1:])
