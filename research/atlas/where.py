"""Where everything lies. The files that may not be passed on are fetched by get_private_files.py into WORK; git ignores that folder.

HIDDEN_CENSUS_WORK   another folder for WORK
HIDDEN_CENSUS_MAP    full (all counts) or open (only counts that may be passed on, see open_map/how_it_was_made)"""
import os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2].as_posix()+'/'
WORK = Path(os.environ.get('HIDDEN_CENSUS_WORK', REPO+'data/local/work')).resolve().as_posix()+'/'
OPEN = os.environ.get('HIDDEN_CENSUS_MAP', 'full') == 'open'
TXT = REPO+'research/atlas/'                                        # small tables beside the code
CHINA = REPO+'research/china/'
MADE = REPO+'open_map/how_it_was_made/' if OPEN else TXT            # the scripts that differ between the two maps
A = WORK+'atlas/'                                                   # C.pkl, the list of cells
SRC = A+'src/'                                                      # tables and web pages that were read
B = A+('open/' if OPEN else 'build/')                               # what a run writes
HY = WORK+'data/'                                                   # HYDE as arrays, borders, Danish parishes
if OPEN and MADE not in sys.path: sys.path.insert(1, MADE)
