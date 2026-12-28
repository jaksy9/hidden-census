"""Ask the open map: people, area, time, country, regions, counts, compare, hide, rebuild. Let an AI ask it: mcp. Test your own method: fetch, check, score."""
from __future__ import annotations

import argparse
import importlib.util
import sys

from . import data, fetch, openmap, score
from .methods import BASELINES


def load(spec: str):
    file, name = spec.rsplit(":", 1)
    s = importlib.util.spec_from_file_location("submitted", file)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return f"{name} ({file})", getattr(m, name)


def main() -> int:
    a = argparse.ArgumentParser(prog="hidden_census", description=__doc__)
    s = a.add_subparsers(dest="do", required=True)
    f = s.add_parser("fetch", help="download the tables that may not be in this repo, from their sources")
    f.add_argument("country", nargs="*", help="default: all")
    s.add_parser("check", help="compare every table with the total printed in its source")
    c = s.add_parser("score", help="score the baselines and your own methods")
    c.add_argument("method", nargs="*", help="file.py:function")
    c.add_argument("--save", action="store_true", help="write results/scores.csv and results/README.md")
    openmap.add_commands(s)
    s.add_parser("mcp", help="start the server through which Claude or another AI can ask the open map")
    o = a.parse_args()
    if o.do != "mcp" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")   # names such as Győr stop a Windows console that is set to another alphabet
    if o.do == "mcp":
        from . import mcp_server
        mcp_server.main()
        return 0
    if o.do in ("fetch", "check", "score") and not (data.ROOT / "data" / "datasets.csv").exists():
        print("This needs the whole repository: git clone https://github.com/jaksy9/hidden-census")
        return 1
    if o.do == "fetch":
        return fetch.main(o.country)
    if o.do == "check":
        return fetch.check()
    if o.do != "score":
        return openmap.run(o)
    r = score.run({**BASELINES, **dict(load(m) for m in o.method)})
    h = score.hyde()
    text = score.summary(r, h)
    print(text)
    missing = [c for c in data.datasets().index if c not in data.available()]
    if missing:
        print("Not scored, run `python -m hidden_census fetch` first:", ", ".join(missing))
    if o.save:
        out = data.ROOT / "results"
        r.round(3).to_csv(out / "scores.csv", index=False)
        h.round(3).to_csv(out / "hyde.csv", index=False)
        (out / "README.md").write_text("# Scores of the baselines\n\nWritten by `python -m hidden_census score --save`. "
                                       "Every number is the mean over the hidden years of a country.\n\n" + text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
