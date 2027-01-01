"""Rules that must hold for every version of this repository. Runs on GitHub for every pull request.

    python tools/check_repo.py            # --strict also refuses paths of one machine in research/
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAY_BE_PASSED_ON = re.compile(r"public domain|CC BY(-SA)?\b(?!-N)|Licence Ouverte|free reuse|a few numbers quoted", re.I)
ACCEPTED = set("ussr1975 romania1930 germany1935 korea1944 manchoukuo1942 nomis1951 nomis2026 hansard1951 dzs2005 surs2021 serbia1905 korea1911 korea1938 occupation1922 kwonshin1977 chakim2012".split())   # sources of the years after 1800 with other words in their licence, each accepted by jaksy9 on 1 January 2027. Only jaksy9 adds one
NOT_ALLOWED = re.compile(r"NC\b|ND\b|none stated|unclear|personal use|all rights", re.I)
KINDS = {".py", ".csv", ".md", ".png", ".txt", ".json", ".c", ".toml", ".sh", ".ini", ".gz", ".yml", ".cff", ""}   # no PDFs, spreadsheets, archives, borders or pickles
LARGEST = 2_000_000
MACHINE = re.compile(r"/home/claude|/root/|/mnt/user-data|[A-Z]:\\Users\\|[\"'](\./)?work/")   # work/ was the folder of the first night, it is not in the repository


def problems(strict: bool = False) -> list[str]:
    out = []
    files = [Path(f) for f in subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()]
    for f in files:
        p = ROOT / f
        if not p.exists():
            continue
        if p.suffix.lower() not in KINDS:
            out.append(f"{f}: files of the kind {p.suffix} do not belong here")
        if p.stat().st_size > LARGEST:
            out.append(f"{f}: larger than {LARGEST // 1_000_000} MB")
        if p.suffix in {".py", ".md", ".json", ".toml", ".sh", ".yml"} and f.name != "check_repo.py":
            t = p.read_text(encoding="utf-8", errors="replace")
            if re.search(r"^(<{7}|>{7}) ", t, re.M):
                out.append(f"{f}: marks of an unfinished merge")
            old = f.parts[0] == "research" or "how_it_was_made" in f.parts
            if MACHINE.search(t) and (strict or not old):
                out.append(f"{f}: path of one machine")
    s = {r["source_id"]: r for r in csv.DictReader(open(ROOT / "open_map" / "sources.csv", encoding="utf-8"))}
    for k, r in s.items():
        if k not in ACCEPTED and (not MAY_BE_PASSED_ON.search(r["licence"]) or NOT_ALLOWED.search(r["licence"])):
            out.append(f"open_map/sources.csv: {k} has the licence {r['licence']!r}")
        if not r["link"].startswith("http"):
            out.append(f"open_map/sources.csv: {k} has no link")
    for f in ("counts.csv", "counts_after_1800.csv", "totals_after_1800.csv"):
        used = {k for r in csv.DictReader(open(ROOT / "open_map" / f, encoding="utf-8")) for k in r["source_id"].split(";")}
        out += [f"open_map/{f}: source {k} is not in sources.csv" for k in sorted(used - set(s))]
    for r in csv.DictReader(open(ROOT / "open_map" / "disasters.csv", encoding="utf-8")):
        if not r["source"]:
            out.append(f"open_map/disasters.csv: {r['disaster']} {r['start']} has no source")
    return out


if __name__ == "__main__":
    p = problems("--strict" in sys.argv)
    print("\n".join(p) or "All rules hold.")
    sys.exit(bool(p))
