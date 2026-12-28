# Roadmap

**Goal.** The best open map of how many people lived where before 1800, with honest ranges, that researchers and their AI use instead of HYDE.

**What we have.** 1,282 regions of Europe and East Asia, 1000 to 1800, every number with a range and its sources. On 47 hidden counts it puts 9.7 % of the people into the wrong region, HYDE 14.4 %.

**What we do not build**
- a game, or a simulation of single people
- a new model where a simple rule does as well ([what we tried](docs/log.md))
- numbers without a source, or ranges that we did not test
- a website or an app, until researchers ask for one

## Tasks
Only one task is "now". Order and content are decided by jaksy9.

### 3. A version that can replace HYDE in a program (Europe first)
The same grid (5 arc minutes), units, names and file formats as HYDE 3.5, plus one file each for the low and the high end of the range.
**Done when:** the cells of every region add up to the open map (0.1 %), a script that reads HYDE's people per cell reads our files without a change, and a side-by-side check with HYDE is in the repository.
**To decide:** what stands outside Europe, HYDE's numbers or nothing.

### 4. China with borders that everybody may use
**Done when:** the cells of China can be published, or a note says why not.

From 8 January 2027: look in Harvard Dataverse for counts by prefecture between 1393 and 1820 (CHGIS, Skinner, Cao Shuji). Read the licence before any download.

### 5. Trust (needs jaksy9)
A fixed version with a permanent link, the write-up as a preprint, a historian who reads the method. Before that: somebody tries the one-click file in Claude Desktop with real questions, nobody has done it yet.

### 6. Low risk merges itself
GitHub merges a pull request of low risk without jaksy9 if it only changes `docs/` or this file. The conditions are in [REVIEW.md](REVIEW.md).
**Done when:** after the merge, one real pull request that meets all conditions was merged by GitHub as one commit, and one with a changed code file and the same verdict stayed open.

### Later
More of the world. Farmland last.

## Ideas
Not decided. Add one line each.
- A script for the list of map cells with their regions of today, and for the pictures of the full map. We have only the results.
- Three names of Chinese regions are misspelt in `research/atlas/atlas_regions_free.csv` (Chengdufu, Lan Zhoufu, Suntian Fu). `open_map/regions.csv` has them right.

## Done
- 28 December 2026: the full map can be rebuilt in a fresh cloud session, less than 0.001 % different (task 2). [How](research/atlas/README.md#work-it-out-again)
- 28 December 2026: the workplace in the cloud was checked (task 1). [What works](docs/workplace.md)
- 28 December 2026: open map, commands and server for AI, test of a simulation, great disasters between the centuries
