"""Which part of the people of today's province of Liaoning lived in the counties of the tables of 1919 and 1940?

  python research/timespan/counts/east_asia/liaoning.py FOLDER     FOLDER holds the files of the private data set

The west of the province, around Chaoyang and Fuxin, then belonged to Jehol, and Jehol stands in neither table. In 1940 only its western half did.
The people are those of HYDE 3.5 in 1800, the counties those of geoBoundaries in 2017. make.py uses the two numbers that this script prints.
Needs numpy and shapely.
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from shapely import contains_xy
from shapely.geometry import shape
from shapely.ops import unary_union

WEST = ("Chaoyang", "Beipiao", "Lingyuan", "Jianping", "Harqin", "Kala", "Kelaqin", "Jianchang", "Fuxin", "Qinghemen")
IN_1940 = ("Chaoyang", "Beipiao", "Fuxin", "Qinghemen")       # then in the province of Chinchow, which the table has


def main(folder):
    counties = json.load(open(Path(folder) / "borders" / "geoBoundaries 2026 - prefectures of China (simplified).geojson", encoding="utf-8"))["features"]
    counties = [c for c in counties if (c["properties"].get("ADM1_NAME") or "").startswith("Liaoning")]
    west = [c for c in counties if any(w in c["properties"]["shapeName"] for w in WEST)]
    with zipfile.ZipFile(Path(folder) / "maps" / "HYDE 3.5" / "1800AD_pop.zip") as z:
        name, = (n for n in z.namelist() if n.lower().startswith("popc"))
        grid = np.loadtxt(io.TextIOWrapper(z.open(name)), skiprows=6)
    rows, columns = slice(46 * 12, 52 * 12), slice(298 * 12, 307 * 12)          # 44 to 38 degrees north, 118 to 127 degrees east
    x, y = np.meshgrid(-180 + (np.arange(columns.start, columns.stop) + .5) / 12, 90 - (np.arange(rows.start, rows.stop) + .5) / 12)
    people = np.clip(grid[rows, columns], 0, None)

    def lived(some):
        return people[contains_xy(unary_union([shape(c["geometry"]) for c in some]), x, y)].sum()

    print("the west:", ", ".join(sorted(c["properties"]["shapeName"] for c in west)))
    print(f"1919: {1 - lived(west) / lived(counties):.3f}")
    print(f"1940: {1 - lived([c for c in west if not any(w in c['properties']['shapeName'] for w in IN_1940)]) / lived(counties):.3f}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
