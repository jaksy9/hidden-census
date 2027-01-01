"""Packs the server and the open map into one file for Claude Desktop, hidden-census.mcpb, which is installed with a few clicks.

    python tools/build_extension.py [folder for the file]

The file holds the code and the tables. Claude Desktop fetches Python and the packages itself (server type "uv" of the MCPB format, version 0.4).
"""
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hidden_census import __version__  # noqa: E402

TOOLS = dict(people="People of one or several places in a year, with range and evidence", people_over_time="The same for every century up to 1800, then 1850, 1900, 1950, 2000 and 2020", list_regions="The regions of a country with their numbers",
             old_counts="The counts behind a region, with sources", great_disasters="The plagues, wars and famines that the map knows", compare_with_hyde="Where the map and HYDE differ", hide_a_count="Hide a count and work it out from the others", how_reliable="The record of the map on hidden counts")
MANIFEST = dict(
    manifest_version="0.4", name="hidden-census", display_name="hidden-census: people by region, 1000 to 2020", version=__version__,
    description="How many people lived where in Europe, China, Japan and Korea from 1000 to 2020, with ranges and sources.",
    long_description="1,282 regions, worked out from 4,490 old counts up to 1871 and 6,932 counts, estimates and numbers out of data sets for the years after 1800. Every number comes with an 80 % range, the counts behind it and their sources. Runs on your computer, needs no key, and sends nothing to us. Made with an AI and not checked by a historian yet.",
    author=dict(name="jaksy9", url="https://github.com/jaksy9"), repository=dict(type="git", url="https://github.com/jaksy9/hidden-census"), homepage="https://github.com/jaksy9/hidden-census",
    documentation="https://github.com/jaksy9/hidden-census/blob/main/docs/use-with-ai.md", support="https://github.com/jaksy9/hidden-census/issues",
    server=dict(type="uv", entry_point="server.py", mcp_config=dict(command="uv", args=["run", "--directory", "${__dirname}", "server.py"])),
    tools=[dict(name=k, description=v) for k, v in TOOLS.items()], keywords=["history", "population", "demography", "HYDE"], license="MIT AND CC-BY-SA-4.0", compatibility=dict(platforms=["darwin", "win32", "linux"]))
PYPROJECT = f"""[project]
name = "hidden-census-extension"
version = "{__version__}"
requires-python = ">=3.11"
dependencies = ["numpy>=1.26", "pandas>=2.2", "mcp>=2,<3"]

[tool.uv]
package = false
"""


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "dist") / "hidden-census.mcpb"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("manifest.json", json.dumps(MANIFEST, indent=1, ensure_ascii=False))
        z.writestr("pyproject.toml", PYPROJECT)
        z.writestr("server.py", "from hidden_census.mcp_server import main\n\nif __name__ == \"__main__\":\n    main()\n")
        for f in ("__init__.py", "openmap.py", "after_1800.py", "mcp_server.py"):
            z.write(ROOT / "hidden_census" / f, f"hidden_census/{f}")
        for f in sorted(p for p in (ROOT / "open_map").iterdir() if p.is_file()):
            z.write(f, f"open_map/{f.name}")
        for f in ("LICENSE", "DATA_LICENCES.md"):
            z.write(ROOT / f, f)
    print(out, round(out.stat().st_size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
