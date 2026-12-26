"""Writes docs/sources.md from docs/sources.csv. Add a source to the CSV, then run this."""
import csv
import re
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "docs"
rows = list(csv.DictReader(open(D / "sources.csv", encoding="utf-8-sig")))
old = (D / "sources.md").read_text(encoding="utf-8")
intro = re.sub(r"\d+ links\.", f"{len(rows)} links.", old[: old.index("## Contents")])
intro = re.sub(r"\*\*\d+ sources are saved", f"**{sum(bool(r['file_on_pc']) for r in rows)} sources are saved", intro)
sections = list(dict.fromkeys(r["section"] for r in rows))
out = [intro + "## Contents\n"]
for s in sections:
    slug = re.sub(r"[^a-z0-9 -]", "", s.lower()).replace(" ", "-")
    out.append(f"- [{s}](#{slug}): {sum(r['section'] == s for r in rows)}")
for s in sections:
    out.append(f"\n## {s}\n")
    for r in rows:
        if r["section"] != s:
            continue
        title = r["title"].replace("[", "(").replace("]", ")").replace("|", "/").rstrip(".")
        by = ", ".join(x for x in (r["authors"], r["year"]) if x)
        why = r["what_for"] if (not r["authors"] or s == "Tables of old counts") and r["what_for"] != r["title"] else ""
        tail = [f"Read: {r['how_far_read'].removeprefix('read ')}"] if r["how_far_read"] else []
        tail += [f"File: `{r['file_on_pc']}`"] if r["file_on_pc"] else []
        out.append(f"- {by + ': ' if by else ''}[{title}]({r['link']})." + (f" {why.rstrip('. ')}." if why else "")
                   + (" (" + ". ".join(tail) + ")" if tail else ""))
(D / "sources.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print(len(rows), "sources")
