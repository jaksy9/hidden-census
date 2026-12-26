"""How long does HYDE keep every province at the same share of its country? Writes baselines/hyde35_province_shares.csv.

  python tools/hyde_province_shares.py FOLDER

FOLDER holds subpop_4apr2025 (.csv or .txt) and general_files.zip from https://public.yoda.uu.nl/geo/UU01/F45D44.html.
A share counts as unchanged while less than 0.1 % of the country's people sit in another province than in the year 1000.
"""
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

folder = Path(sys.argv[1])
p = pd.read_csv(next(f for f in folder.iterdir() if f.name.startswith("subpop")))
p = p.rename(columns=lambda c: c if c == "isolink" else int(c[1:]))
p = p.set_index(p.pop("isolink").astype(int))
codes = pd.read_excel(io.BytesIO(zipfile.ZipFile(folder / "general_files.zip").read("HYDE_country_codes.xlsx")), usecols=[0, 1])
name = dict(zip(codes.iloc[:, 0], codes.iloc[:, 1].astype(str).str.strip()))
name.update({826: "United Kingdom", 180: "Congo, Dem. Rep."})
years = [y for y in p.columns if 1000 <= y <= 2020]

rows = []
for code, q in p.groupby(p.index // 1000):
    if len(q) < 4 or q[1300].sum() < 200:  # thousands
        continue
    share = q[years] / q[years].sum()
    moved = 50 * share.sub(share[1000], axis=0).abs().sum()
    first = next((y for y in years if moved[y] > 0.1), None)
    rows.append(dict(code=code, country=name.get(code, ""), provinces=len(q), million_1300=round(q[1300].sum() / 1000, 2),
                     first_change=first, **{f"moved_{y}": round(moved[y], 2) for y in (1300, 1500, 1700, 1800, 1850, 1900, 1950, 2000)}))
d = pd.DataFrame(rows).sort_values("million_1300", ascending=False)
d["first_change"] = d.first_change.astype("Int64")
d.to_csv(Path(__file__).resolve().parent.parent / "baselines" / "hyde35_province_shares.csv", index=False)
last = d.first_change.fillna(9999)
for y in (1700, 1800, 1850, 1900, 1950):
    print(f"no province changed its share up to {y}: {(last > y).sum()} of {len(d)} countries")
