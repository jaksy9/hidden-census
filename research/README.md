# Research of 25 to 28 December 2026

- `simulation/`: does a simulation of births, deaths and moves help between two counts? No, but a list of great disasters does.
- `hyde_format/`: the open map in HYDE's own files, and both side by side.
- `timespan/`: which sources exist for 1800 to 2020, country by country, with rights.
- `notes/`: what the literature says, with links. Each source is marked with how far it was read. All links in one list: [docs/sources.md](../docs/sources.md).
- `experiments/`: the code of the night and its score tables. It is a record, not a finished program. The input tables are not in this repo; `research/atlas/get_private_files.py` fetches them from our private data set, and new results go to `data/local/work/first_night/out/`. `nn_gap.py` also needs scikit-learn. It takes the number of invented worlds to learn from as its argument. The number behind `nn_scores.csv` was not written down, so that table does not come out the same. In `v2_england.csv` and `v2_ireland_sweden_japan.csv` the ranges differ a little, because the simulation draws at random. The methods that proved useful are in `hidden_census/`.

| Question | Code | Scores in `results/` |
|---|---|---|
| Do simple methods and a group simulation differ? | `run_regions.py`, `histsim.py`, `run_v2.py`, `smoother2.py` | `regions_scores.csv`, `regions_scores2.csv`, `v2_*.csv` |
| Does a statistical map model help? | `gp_rival.py` | `gp_scores.csv` |
| Does a neural network help? | `nn_gap.py` | `nn_scores.csv` |
| How far apart may two counts be? | `gap.py` | `gap_scores.csv` |
| Do real wages help the simulation? | `sim_wages.py`, `sim_wages_county.py`, `wage_test.py` | `sim_wages*.csv`, `wage_test.csv` |
| Which clues are worth most? | `clues.py` | `clues_result.csv` |
| Can villages as counts replace single persons? | `people_vs_groups.c`, `plague_groups.c` | `pvg_summary.csv` |
| Do AI models know the tables by heart? | | `ai_direct_scores.csv`, `ai_recall_more.csv` |
| Do AI peasants react like real ones? | | `ai_peasants.csv` |
