# How to make a new version

When the numbers of the open map change. A normal change of code or text needs no new version.

1. `python -m hidden_census rebuild --save`, then `python -m pytest -q` and `python tools/check_repo.py`.
2. Hidden counts before and after, for all countries. Correct every number in the texts that changed: `README.md`, `AGENTS.md`, `open_map/README.md`, `docs/use-with-ai.md`, `hidden_census/mcp_server.py`, `tools/build_extension.py`.
3. New version number `year.month.day.n` in `hidden_census/__init__.py`, in the citation in `AGENTS.md` and in `CITATION.cff`.
4. The one-click file `hidden-census.mcpb` is a zip. Take the last one from the private data set (`Claude extension/`), replace `hidden_census/`, `open_map/`, `DATA_LICENCES.md` and `pyproject.toml` in it, and set the new version and the number of old counts in its `manifest.json`. Start its `server.py` once before you save it there.
5. The [files in HYDE's format](../research/hyde_format/README.md) name the version they were made from. Make them again only if jaksy9 wants a new release of them.
6. The viewer holds a copy of all numbers. Make it again: `python tools/build_viewer.py OUT.html`, then `python tools/check_viewer.py OUT.html`. jaksy9 puts it into the release.
7. One line under "Done" in `ROADMAP.md`. jaksy9 merges, and decides about a release on GitHub.
