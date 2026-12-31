# Plan: the open map in HYDE's own files

**Built on 29 December 2026:** [what came out](../research/hyde_format/README.md). The numbers below are those of the trial.

Plan of 29 December 2026 for task 3 of the [roadmap](../ROADMAP.md), written after a [trial](../research/hyde_format/trial.py).

**Goal.** Whoever reads HYDE's people per cell today changes the folder and nothing else, and has our people in Europe, with a low and a high end.

**May we use HYDE's numbers? Yes.** The [record of the data set](https://api.datacite.org/dois/10.24416/uu01-f45d44) says CC BY 4.0, the readme in the files says "The Creative Commons License (CC BY 3.0) applies to all of the HYDE data". Both allow a changed copy if HYDE is named and the change is stated. Our files get CC BY-SA 4.0 like the open map. The page of the data set refuses programs and was not opened.

**What we make**
- `popc` (people per cell) and `popd` (people per km²) for 1000, 1100 ... 1800, in three folders `baseline`, `lower` and `upper`, with the file names of HYDE: `popc_1600AD.asc` in `1600AD_pop.zip`.
- **Europe is ours,** built from the open map, not from the full map. **Everything else is HYDE 3.5 unchanged,** as jaksy9 decided on 29 December 2026, also Japan, Korea and China. HYDE's numbers stand there in all three folders: they are no range. **Changed by jaksy9 on 30 December 2026:** Japan, Korea and Mongolia are ours too, China stays HYDE's, and the release waits until the map reaches 2020.
- One more grid says for every cell whether the number is ours or HYDE's, and one gives our region.
- **Not in it:** towns (`urbc`, `rurc`, `uopp`), farmland and the years between the centuries. A program that needs these files of HYDE will not find them.
- **The readme must warn:** nobody may add up the cells of `lower` or `upper` over several regions. For France in 1600 that gives 10.9 to 31.9 million, the right range is 15.7 to 21.8 million (`python -m hidden_census area France 1600`).

**How people are spread inside a region.** By the rule of the full map ([grid.py](../research/atlas/grid.py)): mostly even over the land where HYDE has people in 1800, more like HYDE where a region is large. In two counties of [England](../research/england/README.md) and in the [Low Countries](../research/map_1470/README.md) even was better than HYDE's pattern. So a single cell is a guess, only the region rests on counts, and the readme of the files must say so.

**The trial** with six years of HYDE 3.5 and version 2026.12.29.2 of the open map:

| | 1000 | 1300 | 1400 | 1600 | 1700 | 1800 |
|---|---:|---:|---:|---:|---:|---:|
| Europe, ours, million | 36.1 | 80.7 | 60.6 | 98.8 | 113.4 | 185.2 |
| The same cells in HYDE, million | 35.8 | 81.6 | 59.1 | 98.9 | 112.4 | 182.9 |
| People in another cell than in HYDE | 19 % | 20 % | 21 % | 21 % | 21 % | 23 % |

- The cells of 924 of the 926 regions add up to the open map: the largest miss is 0.015 % and comes from rounding, allowed is 0.1 %. This holds for the new grid of regions, not for `open_map/cells.csv.gz`, because of the next two points. **The other two,** Föglö and Kumlinge in Åland (1,707 people in 1800), are sea in HYDE. The trial leaves them out. In the build they go to the nearest island with land and are checked together with it.
- 5,064 cells of HYDE on coasts and between our regions lie in none of them (2.3 million people in 1800). Left alone, these people would count twice, so each cell goes to the nearest region. This is the one new setting: a piece of such land counts only if no cell of it is more than 5 cells from our regions. With 6, Jersey would come in, which is not on our map.
- **Where our map ends on land** (Russia, Turkey, Kazakhstan, Morocco), the cells beyond the edge stay HYDE's. In the trial, 18 coast cells of Greek islands such as Samos, Chios and Kos stay HYDE's too, because on the grid they touch Turkey, so 4,691 people in 1800 count twice. The build has to put this right.
- One packed `popc` has 12 MB, so 54 files need about 650 MB, too much for the repository.

**Steps, one pull request**
1. `tools/build_hyde_format.py` makes all files from the open map and a folder with HYDE. Tests: sums of the regions; a list by country of every changed cell outside `cells.csv.gz`, and of every cell near our regions that stays HYDE's (3,606 in the trial, with 1.5 million people in 1800); all other cells like HYDE; no cell below 0; low ≤ people ≤ high.
2. Two programs read our files as they read HYDE's, without a change: the reader in `tools/build_hyde_baseline.py` and a common map program (rasterio).
3. Side by side with HYDE in the repository: totals by country and century, one map, and how far the cells of both are off in the places of the Low Countries around 1470, also if HYDE is closer. No blind test: these places already spoke for the rule.

**The files are made from the newest open map** and name its version. The [repair of the old provinces of Naples](../open_map/README.md#the-old-provinces-of-naples-repaired-on-29-december-2026) is in since version 2026.12.29.2, so the build does not have to wait for it any more.

**Done when:** the three points of task 3 hold, and jaksy9 has the files.

**Decided by jaksy9** on 29 December 2026: the plan is OK, a fresh thread builds it. The files lie in a release on GitHub, which jaksy9 publishes. The script is in the repository for everybody who wants to make them.

**HYDE 3.5 is there for all nine centuries.** jaksy9 downloaded 1100, 1200 and 1500 on 29 December 2026. The trial does not use them yet. They lie in the private data set (`maps/HYDE 3.5/`, commit `e5df6c74109841b8092312bfeb7e929ca2858f37`). They are the baseline of version 3.5. In all but 21 of the provinces that have cells, their people equal HYDE's own table `subpop_4apr2025.txt`. In these 21 the grid has more, together 0.1 to 0.2 % of the world's people, and it is the same 21 in the other six years.

Trial made with the code of commit `a15932af8bcf11e9c2457d779b490dd489171ea1`. Private data set: `11868632b6796b9ed61ec373322de68d281824d5` (the public files of HYDE 3.5, saved there).
