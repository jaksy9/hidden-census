"""Where the tables and the results of these scripts lie. research/atlas/get_private_files.py fetches the tables; git ignores the folder."""
import os
from pathlib import Path
HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get('HIDDEN_CENSUS_WORK', HERE.parents[1]/'data/local/work')).resolve()
DATA = f'{WORK}/first_night/data/'
OUT = f'{WORK}/first_night/out/'
os.makedirs(OUT, exist_ok=True)
