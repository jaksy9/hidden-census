# Rebuilding an unknown past from a model plus sparse, uncertain evidence

Reading marks: **[F]** = methods and results read; **[A]** = not read in full (abstract, project page or part of the text only). Most [F] papers were read through a tool's summary of the full text (some cut off), so check a number before publishing it. "sd 0.15" = roughly plus/minus 15%.

**Short answer.** Maps used today are mostly interpolation plus expert judgement, and are rarely tested. The pieces we need exist and work elsewhere. I found nobody who has simulated regional population for about 1-1800 CE *and* conditioned it on known counts with error ranges *and* tested it on hidden numbers.

## 1. How today's maps are made, and how good they are

| Map | How population is made | Stated uncertainty |
|---|---|---|
| [HYDE 3.2, Klein Goldewijk 2017](https://doi.org/10.5194/essd-9-927-2017) [F] | Before 1950 mainly McEvedy & Jones, Livi-Bacci, Maddison, Populstat. One series per present-day province; larger old units split by fractions. On the ~9 km grid, today's pattern fades back into soil, slope and water weights | ±75% (1 CE), 50% (850), 25% (1700), 10% (1800), 5% (1900). Partly literature, partly own judgement. No formal validation |
| [KK10, Kaplan 2010](https://doi.org/10.1177/0959683610386983) [F] | 209 regions, yearly, 1000 BCE-1850, mostly McEvedy & Jones; China from provincial data | World 3,000 years ago: 50-225 million |
| McEvedy & Jones 1978, judged by [Guinnane 2023](https://doi.org/10.1017/S0022050723000293) [F] | Expert guesses, often one country copying another's curve | None. England 1650-1700: +0.26%/yr against -0.07% in Wrigley & Schofield |

HYDE 3.3 against 3.2.1: world urban population in 1920 is 172 million lower (-31%), rural 204 million higher ([PIK comparison](https://www.pik-potsdam.de/~volkholz/hyde_versions_diff.pdf)). HYDE 3.5: data deposits exist; I could not open a method paper.

**Tests with numbers**

| Test | Result |
|---|---|
| [HANZE, Paprotny 2023](https://doi.org/10.1038/s41597-023-02282-0) [F]: European municipalities, guessed backwards | Average error ~20% by 1960, ~40% by 1870 (Austria); mostly better than HYDE |
| [Zheng 2026](https://doi.org/10.1038/s41597-026-07086-6) [F]: China 1820, prefecture totals known, 674 counties checked | R² 0.46 from terrain and town position; 0.69 after adding 15% to capitals, a value picked on the same data. Northwest: only 0.11 before tuning |
| [Wang 2026](https://doi.org/10.1038/s41597-026-08178-z) [F]: Yellow River 1000-2000 | 3-10% below HYDE 3.1 after 1800, larger gaps before. Authors: matching totals is consistency, not proof |
| Guinnane 2023 [F]: splitting regional totals with a fixed rule, US states in 1900 | Median error 20% (by later population share), 44% (by area) |
| [Láng-Ritter 2025](https://doi.org/10.1038/s41467-025-56906-7) [F]: *modern* maps, 307 dam resettlements | Rural people underestimated by 53% (WorldPop) to 84% (GHS-POP) |

Meaning for us: HYDE is a rival to beat, never the truth. Our 14-16% with known national total looks good beside these, but the measures differ and it is one country.

## 2. Bayesian and demographic reconstruction

- **Inverse projection** (Lee) runs births and deaths forward from a start population. **Back projection** (Wrigley & Schofield) runs backward from a census and also claims migration. Lee found the backward solution unstable, and calls migration from baptisms, burials and an end count alone mathematically undeterminable ([Lee 2003](https://escholarship.org/content/qt9cc4263w/qt9cc4263w.pdf) [F]). **So: simulate forward, and let the evidence correct it.**
- **Bayesian reconstruction** ([Wheldon 2013](https://doi.org/10.1080/01621459.2012.737729) [F]): counts, fertility, mortality and migration all uncertain, tied by exact accounting. Hidden Burkina Faso census missed by 3.9%; 95% ranges held the truth 89-97% of the time in the simulated cases I saw. Needs age data.
- **Subnational** ([Alexander & Alkema 2022](https://doi.org/10.1215/00703370-10216406) [F, preprint]): Kenya 2019 hidden; error a third of straight-line extrapolation (RMSE 0.010 against 0.031); 90% ranges held 87-92%.
- **Closest historical case** ([Voutilainen 2020](https://doi.org/10.1007/s13524-020-00889-1) [F]): Finland 1647-1850, 177 parish units, censuses from 1749. Range 26% wide in 1647, under 10% by 1738, under 2% in 1749. The 1696/97 famine: -20.6% (range 14.8-26.8). Assumes zero migration.
- **Few counts, many places (WorldPop)**: [Nigeria](https://doi.org/10.1073/pnas.1913050117) [F], 1,141 small surveys: typical miss 43% per ~3 ha cluster, 95% range held 94.5%; with a whole state hidden, R² for counts fell from 0.26 to 0.08. [DR Congo](https://doi.org/10.1038/s41467-022-29094-x) [F], 905 clusters with building outlines: R² 0.79, coverage 90.5%. Honest ranges are achievable; *whole unseen regions* are the hard part.
- **Splitting known totals**: [Puffin 2026](https://arxiv.org/abs/2610.11914) [F] barely beats regression (Germany, R² 0.56 against 0.54); its ranges did not transfer to other unit types (coverage 0.32-1.00).

## 3. Pulling a simulation towards data

| Method | Size handled | What fails |
|---|---|---|
| Particle filter | 10,000 particles for 30-40 agents ([Malleson 2020](https://doi.org/10.18564/jasss.4266) [F]) | Needs grow exponentially: 10¹¹ particles at 200 independent dimensions ([Snyder 2008](https://doi.org/10.1175/2008MWR2529.1) [F]). Their fit gives ~2x10⁸ for 38 counties x 4 years (own calculation, rough) |
| Ensemble Kalman filter on agent models | 300,000 agents, 400 members ([Cocucci 2022](https://doi.org/10.1371/journal.pone.0264892) [F]): correct *counts per district*, then relabel persons | [Ward 2016](https://doi.org/10.1098/rsos.150703) [F]: error 549, while "same as last week" scored 330. A simple rival won |
| Ensemble smoother, repeated (ES-MDA, [Emerick & Reynolds 2013](https://doi.org/10.1016/j.cageo.2012.03.011) [A]) | Typically 4-8 repeats, 50-200 members | Ranges collapse: share of variance left 6% (50 members), 16% (100), 24% (200) against 42% in a 5,000-member reference ([Silva 2025](https://arxiv.org/abs/2506.13362) [F]) |
| Climate of the last millennium ([Tardif 2019](https://doi.org/10.5194/cp-15-1251-2019) [F]) | 100 members x 51 repeats, each leaving out 25% of the clues; skill for global temperature 0.32 to 0.59 with better clues | No skill beyond the model's average where clues are missing |
| Approximate Bayesian computation (ABC) | 2 million runs for a growth model on radiocarbon dates ([Wilson 2026](https://doi.org/10.1016/j.jas.2026.106523) [A]); 4 x 250,000 on Rapa Nui ([DiNapoli 2021](https://doi.org/10.1038/s41467-021-24252-z) [F]) | Fits only a few numbers at a time |
| Emulator + history matching ([Andrianakis 2015](https://doi.org/10.1371/journal.pcbi.1003968), PubMed 25569850 [F]) | 22 inputs, 18 outputs, 9 rounds, 220 settings tried in round 1; plausible space 10¹¹ times smaller | Two outputs could not be emulated at first |
| Neural networks trained on simulations (SBI/NPE) | 31 parameters with 3 million runs ([Deistler 2025](https://arxiv.org/abs/2508.12939) [F]); 11 birth-behaviour parameters from aggregate rates ([Ciganda 2025](https://arxiv.org/abs/2506.22607) [F]) | Every method tested was overconfident on at least one task ([Hermans 2021](https://arxiv.org/abs/2110.06581) [F]). With a wrong simulator all can fail badly; averaging several networks helps only partly ([Cannon 2022](https://arxiv.org/abs/2209.01845) [F]) |

Brute force is dear: tuning 5 parameters of a 100-settlement model took ~500 million runs, 200,000 CPU hours ([Schmitt 2015](https://arxiv.org/abs/1502.06752) [F]).

**Python tools (PyPI, checked today):** iterative_ensemble_smoother 1.3.0, pyesmda 1.0.0, dapper 1.9.0 (data assimilation); numpyro 0.23.0, pymc 6.5.1 (exact Bayes); sbi 0.28.1, bayesflow 2.1.1 (neural); pyabc 0.13.1; scoringrules 0.12.0.

## 4. Who else is doing this

**ESTER** ([CORDIS](https://cordis.europa.eu/project/id/101171036), [methods page](https://ester-project.org/methods/)): EUR 1.98 million, September 2025 to August 2030, Kiel, Martin Hinz. Europe and Western Asia, 12,000-2,000 years ago, 50-year steps. Method: hierarchical Bayesian state-space model joining radiocarbon dates, sites, pollen and more; checks against historical benchmarks are planned. [No findings yet](https://ester-project.org/findings/). **It stops about where we start.**

**Swiss pilot** ([Hinz et al., version 2, 16 December 2026](https://doi.org/10.31235/osf.io/dbcag_v2) [A], full text not reachable): a hidden population curve drives four clues (radiocarbon, site counts, pollen openness, tree-ring-dated lake villages), each with its own error model. Result: under 1 to about 4 persons/km², with wide ranges. The clues give timing and shape, **not the level**; that comes from published expert estimates. No accuracy against known numbers is given in the summary.

**Nearest neighbours for 1-1800 CE**

| Work | Simulates? | Uses known counts? | Ranges? |
|---|---|---|---|
| Voutilainen 2020, Finland | Yes, simple | Yes | Yes |
| [Palma 2019](https://doi.org/10.1080/01615440.2019.1666762) [F, working paper], Portugal 1527-1864, 6 regions, 71 parishes | No, bookkeeping between counts | Yes | No |
| Wang 2026, Yellow River; Zheng 2026, China 2-1820 | No, interpolation and splitting | Yes | No |
| [Bennett 2022](https://doi.org/10.1371/journal.pone.0261816) [F], Old World 1500 BCE-1500 CE | Yes, no plagues | Only compared with KK10 | Run spread only |
| [Breslavsky 2026](https://doi.org/10.21237/c7clio.52841) [A], Kyiv state 700-1015 | Yes (equations on a map) | Unclear | Not stated |

My search was mostly in English, so call the gap "none found", not proven.

## 5. Scoring fairly when the "truth" is uncertain

- Use a **proper score**, one you cannot improve by lying about your certainty: CRPS on log population ([Gneiting & Raftery 2007](https://doi.org/10.1198/016214506000001437) [A]). Show coverage *and* width beside it.
- Scoring against noisy records rewards matching the noise ([Ferro 2017](https://doi.org/10.1002/qj.3115) [A]; [Bessac & Naveau 2021](https://doi.org/10.5194/ascmo-7-53-2021) [F]). Own calculation, guess and record each with sd 0.15:

| | Naive scoring | Guess widened by record error |
|---|---|---|
| Coverage of a *perfect* 80% range | 63.5% | 80% |
| Spread that scores best (correct: 0.15) | 0.21, too wide | 0.15 |

  A perfect guess still "misses" by 10% in the typical county if records have sd 0.15; if English records are that noisy, this is nearly half of the squared error behind our 14-16%. **Fix: add the record error to every method's guess before scoring.** Our `bench.py` does not do this yet: `covered80` compares the raw range with the raw record.
- **Lessons from other blind tests**
  - [CASP16](https://predictioncenter.org/casp16/doc/presentations/Day-1/Day1-03-Kryshtafovych-CASP16_intro.pdf): about 100 targets, 200 groups; two targets dropped because the answer had become public.
  - [M5](https://doi.org/10.1016/j.ijforecast.2022.04.005) [F]: only 7.5% of teams beat a very simple method.
  - [WeatherBench 2](https://doi.org/10.1029/2023MS004019) [F]: fixed test year, open code; the chosen "truth" can favour models built on it.
  - [PMIP, past climate](https://doi.org/10.1007/s00382-013-1922-6) [F]: its distance measure includes data error; newer models were no better.
  - [GHIST 2024](https://doi.org/10.1101/2025.08.05.668560) [F], population history from genes, our closest cousin: one entrant used leaderboard feedback to home in on the answers. They now use a practice set plus a final set with **one** submission.

## 6. Recommended method stack

1. **Evidence table with errors.** Every record gets a spread, a possible bias, and a *shared* multiplier error (one hearth-size factor for all counties). Today `histsim.py` treats county errors as independent, which makes national totals look too certain.
2. **Group simulation as the prior** (what we have), with several rival versions: with and without plague, different migration.
3. **Upgrade the smoother.** Today `condition()` is a single linear correction. That equals map interpolation (kriging) with correlations learned from the simulation, so corrected histories need not obey the model's rules. Move to ES-MDA with 4 repeats that corrects *parameters and starting values*, then re-simulates. Keep 1,000 members or more; with fewer, damp chance long-distance correlations. Our group code's speed (120,000 village-years/s) puts 38 counties x 800 years x 4,000 runs x 4 repeats at about 1.1 hours on one core, treating each county as one unit (own estimate). **Compute is not the bottleneck.**
4. **A plain Gaussian process in space and time as compulsory rival.** If it ties, the simulation adds nothing yet.
5. **Truth check on a toy case:** 3-5 counties solved exactly with numpyro, to see if the smoother's ranges are honest.
6. **History matching** for the few global parameters shared by all countries.
7. **Neural inference only as challenger:** five networks averaged, plus a check that the real data look like the simulated data.
8. **Persons last:** correct group counts, then relabel persons (Cocucci's trick).
9. **Combine methods** with weights learned on other countries, and score as in section 5.

## 7. First three things that could go wrong

1. **The model lacks the event that mattered.** The smoother then gives narrow, wrong ranges; the straight line's 79% miss in 1377 shows how big such an error gets. *Alarm:* known numbers fall outside the simulated cloud. *Fix:* rare large shocks everywhere, an explicit "model is wrong" error, rival simulators.
2. **The evidence is not independent.** Shared multipliers shift all counties together, and many "sources" copy McEvedy & Jones. Clues give shape, not level. *Fix:* shared-error terms, a family tree of sources, no test number that shares a source with an input.
3. **We tune to our own test.** 38 counties hit by one plague are closer to one case than 38, and language models may have read the answers. *Fix:* count hidden *country-years*, not counties; keep one country sealed until a single final submission.

**Not reached:** HYDE 3.1/3.5 method papers and the full Swiss preprint (blocked); [Kaplan's 2017 pollen test](https://doi.org/10.3390/land6040091) of KK10 and HYDE (no text); numbers comparing Lee with Wrigley & Schofield; a correction notice to Palma 2019. Wang and Zheng 2026 were read as full text from PubMed Central.
