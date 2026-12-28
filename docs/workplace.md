# Does the workplace work?

Every tool in the table of [CLAUDE.md](../CLAUDE.md), tried once in a cloud session on 28 December 2026 (task 1 of the roadmap).

| Tool | Works | What was tried |
|---|---|---|
| `python -m hidden_census` | yes | `rebuild` (11,538 numbers, largest difference 0.49 %) and `people Florence 1600` |
| Server for AI (`.mcp.json`) | yes, not on the first start | The first start closed the connection, probably because it was still installing packages. After that it answered twice with its 8 tools |
| `pytest`, `tools/check_repo.py` | yes | 26 passed; "All rules hold." |
| OpenAlex | yes | one search |
| Consensus | **no** | the free searches of this billing period are used up. Use OpenAlex |
| Web search | yes | one search |
| Web fetch | yes | one page of Project Gutenberg |
| `curl` | yes | one PDF from arXiv |
| Sub-agent `source-reader` | yes | Beaufort 1792, page 127, one small table: 27 numbers, all like the page, sums equal the printed totals |
| Sub-agent `checker` | yes | checked this page and found four sentences to correct |
| Claude Science | yes | one small chart with matplotlib |
| Private data set | yes | fetched three files, saved one small test file, fetched it again: the same |
| Private project files | yes | every archive opens, and the start of its fingerprint and its number of files are those in its list |
| Files only on the PC | not tried | no PC was connected. Only when jaksy9 asks for it |

## Good to know
- `hf upload` was tried with a placeholder in place of a key: `HF_TOKEN=hf_dummy hf upload ...`. `hf download` works with and without the placeholder. `hf auth whoami` says "Not logged in", also when all is well.
- `python tools/check_repo.py --strict` finds only 13 of the 30 scripts of task 2, those with a full path of the old machine. The other 17 point to its folder `work/`, which is not in the repository. So the check can pass before task 2 is done.
