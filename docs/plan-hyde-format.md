# Plan: the open map in HYDE's own files

Plan of 29 December 2026 for task 3 of the [roadmap](../ROADMAP.md). Only a [trial](../research/hyde_format/trial.py) exists.

**Goal.** Whoever uses HYDE today changes the folder and nothing else, and has our people in Europe, with a low and a high end.

**May we use HYDE's numbers? Yes.** The [record of the data set](https://api.datacite.org/dois/10.24416/uu01-f45d44) says CC BY 4.0, the readme inside it "CC BY 3.0 applies to all of the HYDE data". Both allow a changed copy if HYDE is named and the change is stated. Our files get CC BY-SA 4.0 like the open map. The page of the data set itself refuses programs, so we read its official record instead.

**What we make**
- `popc` (people per cell) and `popd` (people per km²) for 1000, 1100 ... 1800, in three folders `baseline`, `lower` and `upper`, named and packed like HYDE's: `baseline/1600AD_pop.zip` with `popc_1600AD.asc`.
- **Europe is ours,** built from the open map, not from the full map. **Everything else is HYDE 3.5 unchanged,** as jaksy9 decided, also Japan, Korea and China. HYDE's numbers stand there in all three folders: they are no range.
- One more grid says for every cell whether the number is ours or HYDE's, and one gives our region.
- No towns (`urbc`, `rurc`, `uopp`) and no farmland: the open map knows nothing about them. No years between the centuries.

**How people are spread inside a region.** By the rule of the full map ([grid.py](../research/atlas/grid.py)): mostly even over the land where HYDE has people in 1800, more like HYDE where a region is large. No new setting. In [England](../research/england/README.md) and the [Low Countries](../research/map_1470/README.md) even was better than HYDE's pattern. So a single cell is a guess, only the region rests on counts, and the readme of the files must say so.

**The trial** with the six years of HYDE 3.5 that we have:

| | 1000 | 1300 | 1400 | 1600 | 1700 | 1800 |
|---|---:|---:|---:|---:|---:|---:|
| Europe, ours, million | 36.0 | 80.7 | 60.6 | 98.8 | 113.4 | 185.2 |
| Europe, HYDE, million | 36.0 | 81.9 | 59.3 | 99.2 | 112.8 | 183.6 |
| People in another cell than in HYDE | 19 % | 20 % | 21 % | 21 % | 21 % | 23 % |

- The cells of 924 of the 926 regions add up to the open map: the largest miss is 0.015 %, allowed is 0.1 %. **The other two,** Föglö and Kumlinge in Åland (1,707 people in 1800), are sea in HYDE. They go to the nearest island with land and are checked together with it.
- 6,460 cells of HYDE on coasts and borders lie in none of our regions (3.0 million people in 1800). Left alone, these people would count twice. Each cell goes to the nearest region of the same country, at most 3 cells away.
- One file of `popc` has 12 MB, all 54 files together about 650 MB. That is too much for the repository.

**Steps, one pull request**
1. `tools/build_hyde_format.py` makes all files from the open map and a folder with HYDE. Tests: sums of the regions, everything outside Europe like HYDE, no cell below 0, low ≤ people ≤ high.
2. `tools/build_hyde_baseline.py`, which reads HYDE today, reads our files without a change. So does a common map program (rasterio).
3. Side by side with HYDE in the repository: totals by country and century, one map, and the places of the Low Countries around 1470 as a test of the cells, also if HYDE is closer there.

**Done when:** the three points of task 3 hold, and jaksy9 has the files.

**Open**
1. **Where do the files lie?** Recommended: as a release on GitHub, which jaksy9 publishes, and the script for everybody who wants to make them. The other way is the script alone.
2. **HYDE 3.5 for 1100, 1200 and 1500 is missing.** We have only HYDE 3.2 for these years, and two versions in one series would show jumps that nobody lived through. jaksy9 downloads three files by hand: `1100AD_pop.zip`, `1200AD_pop.zip` and `1500AD_pop.zip` from [HYDE 3.5](https://public.yoda.uu.nl/geo/UU01/F45D44.html), free, about 40 MB each. Until then six of the nine years can be built.

Trial made with the code of commit `1d731677981a75790aa27bde7573a4639041f3a0`. Private data set: `11868632b6796b9ed61ec373322de68d281824d5` (the public files of HYDE 3.5, saved there).
