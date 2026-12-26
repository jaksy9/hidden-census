# AI that writes and improves the model, and neural networks trained on simulated histories

Searched 25 Dec 2026. **No paper was read from first to last page.** [R] = I read the relevant parts in the paper's own text. [S] = read only as an abstract or a machine summary of the page.

## Short answer
- **It works, if the final exam is truly unseen.** Best proof: a live forecasting season (section 1).
- **Our bottleneck is the number of regions, not computing or money.** 200 candidates cost about $0.50 to $20. With 5 regions, the best of 200 *useless* models still looks about 17% better than the baseline.
- **The rival to beat is "steady growth + known disasters"**, not the straight line. In our first runs (NOTES.md) it beats our simulation when a whole year is hidden: England 16.1 against 19.3%, Ireland 7.7 against 11.9%, Japan 3.6 against 3.9%.
- **Order:** ready-made gap fillers first (hours, free), then a small search loop, then our own network.

## 1. LLMs that search for programs, formulas and models

| Work | Tried | Cost | Result | Catch |
|---|---|---|---|---|
| [FunSearch 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10794145) [S] | about 1 million programs | not given | New maths record | Only 4 of 140 runs found it |
| [AlphaEvolve 2025](https://arxiv.org/abs/2506.13131) [R] | thousands | not given; scoring one candidate may take 100 compute-hours | Faster matrix multiplication, data-centre scheduling | Closed |
| [ShinkaEvolve](https://arxiv.org/abs/2509.19349) [R] | 150 | [about $12](https://arxiv.org/abs/2602.16805) | Beat AlphaEvolve's circle packing | A maths puzzle, no noisy data |
| [CodeEvolve](https://arxiv.org/abs/2510.14150) [R] | hundreds to 2,000 | $2 to $27 (open model), $17 to $77 (Gemini 2.5) | Often equal to AlphaEvolve | Three runs |
| [OpenEvolve](https://github.com/algorithmicsuperintelligence/openevolve) [S] | you choose | $0.01 to $0.60 per step | Free code; local models possible | Its page names no guard against overfitting |
| [Simple baselines, NeurIPS 2026](https://arxiv.org/abs/2602.16805) [R] | $20 budget | $20 | **Just asking many times** matched or beat ShinkaEvolve on 4 of 9 maths problems, a simple chain on 6 of 9 | With a noisy judge, winners lost over 10% on the test |
| [LLM-SR](https://arxiv.org/abs/2404.18400) [R] | 2,500 rounds of 4 | not given | Better outside the data range than classic search with 2 million rounds | On [new problems](https://arxiv.org/abs/2504.10415) [R] the best LLM method solved 31.5% |
| [PySR](https://arxiv.org/abs/2305.01582) [R] | millions | free, ordinary processor | Fits numbers as well as LLM methods in that benchmark | Rarely finds the *right* formula |
| [Machine-found travel formulas 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11794706) [S] | 5 chains of 12,000 steps | not given | **Six numbers or fewer** beat a neural network in 21 of 24 comparisons and carried over to 6 unseen US states | No LLM; 6,000 data points |
| [AI Scientist, independent check](https://arxiv.org/abs/2502.14297) [R] | 12 ideas | $42 in all | Seven papers | 5 of 12 experiments crashed; 4 of 7 papers held wrong or invented numbers |

**Disease, ecology, behaviour (closest to us)**
- **[Google's ERA, live season 2025-26](https://arxiv.org/abs/2605.16238) [R].** 90 starting prompts, 207,500 candidates, 54 published in advance. Its mix ranked first for flu, Covid and RSV in the US forecast contests, with errors 9, 4 and 11% below the official mix.
  - Only 2 of 34 single flu models beat the official mix. **Averaging different models beat every single one.**
  - Overfitting showed after 500 to 750 of 2,500 candidates.
- **[LEMMA 2025/26](https://www.biorxiv.org/content/10.1101/2025.07.14.664628.full.pdf) [S]** wrote ecosystem models from short starfish and coral series. Its best LLM scored errors of 0.31 to 0.45; **the human expert's 0.23 was never matched**. No penalty for complexity.
- **[EpiAgent](https://arxiv.org/abs/2602.00299) [R]:** without a check of the model's structure, over 87% of runs gave wrong projections.
- **[ModelSMC](https://arxiv.org/abs/2602.18266) [R]** keeps a weighted *crowd* of models instead of one winner.
- **Behaviour:** [CogFunSearch](https://www.biorxiv.org/content/10.1101/2025.02.05.636732.full.pdf) [S] beat the best human model on unseen subjects in 35 of 36 runs, with 150,000+ programs and 7 days per run. [DisCo](https://arxiv.org/abs/2611.13561) [R] needed 200 candidates and 1 to 2 hours. Without its rule checker, up to 17.8% of accepted models broke the rules.
- **Writing person-by-person simulations:** when 17 LLMs rebuilt one published predator-prey simulation, about 21% of the tabulated tries matched it. GPT-4.1 managed 6 of 6, local open models none ([Fachada 2026](https://arxiv.org/abs/2602.10140) [S]).

## 2. Staying honest with 5 to 10 regions
**Counties inside one region are not independent tests.** They share plague and source. A forest-mapping study scored 0.53 with random test points and 0.14 with whole areas held out ([Ploton 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7486894/) [S]). Data leaks affected 329 papers in 17 fields ([Kapoor 2022](https://arxiv.org/abs/2207.07048) [R]).

**How lucky does the best useless model look?** My simulation. The gain of one simple method over another varies by 17 to 23 points (standard deviation) between our four hidden English years, so I assumed 20, with candidates half alike.

| Regions used for choosing | Best of 20 | Best of 200 | Best of 2,000 |
|---|---:|---:|---:|
| 3 | 15% | 22% | 28% |
| 5 | 12% | 17% | 22% |
| 10 | 8% | 12% | 15% |

**How many sealed regions?** A model that is no better wins all 5 of 5 with a chance of 3%, and at least 7 of 8 with 3.5%. A model that is truly 20% better passes a normal test in 58% of cases with 5 regions and 82% with 8. **So aim for 8.**

| Guard | Evidence |
|---|---|
| Keep three layers: regions for searching, for choosing, and sealed | ERA chose by search score + 2 x a second hidden period, then went live |
| Hide answers *and* scoring code from the AI | Research agents that scored themselves got worse with time; with hidden scoring they kept improving ([AIRA2](https://arxiv.org/abs/2603.26499) [R]) |
| Report a score only when it beats the best by a clear step | [Ladder](https://arxiv.org/abs/1502.04585) [R]: error then grows with the logarithm of the number of tries |
| Few free numbers, automatic rule check | DisCo; the travel formulas |
| Assume the LLM knows the history | Renaming is not enough: GPT-4o rebuilt hidden names and dates ([Lopez-Lira 2025](https://arxiv.org/abs/2504.14765) [R]) |

**A leak we already have:** Japan and Ireland have been scored and looked at. They can now only be used for searching. The sealed exam needs new regions.

## 3. Neural networks trained on simulated histories

| Field | Training data | Result | Limit |
|---|---|---|---|
| Climate maps: [Kadow 2020](https://doi.org/10.1038/s41561-020-0582-5) [S] | climate simulations | Restored the 1877 El Niño pattern; global mean within 0.055 °C on held-out simulations | Real past cannot be checked |
| Climate maps: [Bochow 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11963980) [S] | about 240,000 simulated maps; days on 2 data-centre cards | Error 0.64 °C against 0.81 for kriging (classic map interpolation) | **Worse than kriging when over 80% is missing.** That is our situation |
| Epidemics: [Mantis](https://arxiv.org/abs/2508.12260) [R] | 400 million simulated days | First or second on 15 other diseases. Trained on real data only: error 262% higher. With a 200 times smaller network: 89% higher | Depends on varied simulations |
| Ecology: [Bury 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8488604) [S] | 700,000 random toy systems | Clearly beat the usual warning signs in 6 of 8 tests | Needs long series |

**The gap between simulation and reality is the main danger.** When the simulator is wrong, networks can fail badly while looking sure of themselves, and no tested remedy worked in every case ([Cannon 2022](https://arxiv.org/abs/2209.01845) [R]). An [alarm for unfamiliar data](https://arxiv.org/abs/2406.03154) [R] helps; only hidden real numbers settle it.

**Ready-made networks, no training needed**
- **[MatrixFormer](https://arxiv.org/abs/2610.06751) [R]** fills tables of units by years, exactly our shape. Trained only on synthetic tables, it had the lowest error on all three panel tests: 11.70 against 13.07 for the best classic method on US cigarette sales.
- **[TabPFN](https://pmc.ncbi.nlm.nih.gov/articles/PMC11711098/) [S]** is made for small tables. Its time version was best on 33 data sets: error 0.293 against 0.506 for straight lines ([Le Naour 2026](https://arxiv.org/abs/2511.05980) [R]). Those series are much longer than ours (my reading). [Newer weights are non-commercial; version 2 is free](https://cdn.jsdelivr.net/gh/PriorLabs/TabPFN@main/README.md).

**Graph networks and neural operators:** found only for dense sensors (traffic, air, weather). With 30 to 70 units per region, use neighbour distance as an input instead (my judgement).

## 4. Asking an LLM directly for the number
- **Worth about five real samples** on 178 real statistics ([OpenEstimate](https://arxiv.org/abs/2510.15096) [S]).
- **Too sure of itself:** of 11 models, the best caught the truth in 79% of its "90%" ranges ([QuantSightBench](https://arxiv.org/abs/2604.15859) [R]).
- **As a starting belief:** clear help on 1 of 4 data sets (error -5.8% with 20 cases, gone by 100), slight on two, harmful on one. Errors are shared (0.92 to 0.99), so **asking 20 times is no better than once** ([Zou 2026](https://arxiv.org/abs/2611.27075) [R]).
- **It is no blind guesser** of well-known history. Score it separately as "encyclopedia" (see llm_civilians.md).

## 5. Home PC or rented

| Job | RTX 2060, 6 GB | Rented |
|---|---|---|
| Running candidates, PySR | Yes, on the processor | not needed |
| TabPFN, MatrixFormer on our tables | Likely. TabPFN advises about 8 GB, but runs up to 5,000 rows without a card | not needed |
| Own network, 1 to 5 million parameters | Likely overnight (my judgement) | 100 hours on an RTX 4090: $45 to $89 |
| Map-filling network | No | days on A100 or H100 |

Card prices, December 2026: [Vast.ai](https://markaicode.com/pricing/vast-ai-pricing/) median $0.45 (RTX 4090), $0.80 (A100), $3.24 (H100); [RunPod](https://www.runpod.io/pricing) $0.89, about $2.10, $2.89 to $4.39.

The LLM that writes the code runs online. Cost, my calculation from ERA's use per candidate (10,000 tokens in, 3,000 out) and [Anthropic's prices](https://platform.claude.com/docs/en/about-claude/pricing?hl=en); long hidden reasoning would raise it.

| | 200 candidates | 207,500 (Google's scale) |
|---|---:|---:|
| Haiku 5.5 | $0.50 | $520 |
| Sonnet 5.6 | $10 | $10,400 |
| Opus 5.6 | $20 | $20,800 |

## 6. Proposal: a first loop

1. **Seal first. This is the hard part.** Collect about 8 new regions, for example Sweden, and parts of China only where sources and disasters differ. A script stores them unscored, with a checksum. Search on England, Ireland and Japan (long gaps only: over short ones a straight line is just 1 to 2% off once the total is known).
2. **Fix the rivals:** steady growth + known disasters, MatrixFormer, TabPFN, PySR.
3. **What the AI writes:** one function. In: known counts, years, coordinates, the disaster table that every method gets. Out: a middle value and a range.
4. **Automatic rules:** at most 6 free numbers, no place names, years or large constants, no files or network. Renaming regions and shifting all years must not change the result.
5. **Score:** error divided by the best rival's error, each region counting the same, plus a small charge per free number and for ranges that miss too often. Tune on two regions, score on the third, rotate. **With only three search regions, treat any gain below about 22% as possible luck.**
6. **Budget:** 200 candidates, half "ask afresh", half "improve the best". Three repeats with Sonnet: about $30.
7. **Keep the average of 3 to 5 different good models**, not the single winner.

**How to know the loop itself works, before believing any result**
- **Planted truth:** simulate worlds with a secret rule, such as "plague hit crowded counties harder". The loop must find it.
- **Nothing to find:** shuffle the counties. The loop must *not* show a gain on sealed data.
- **Plain asking:** if it does as well as evolving, drop the evolution.
- **Final exam, once:** write down the chosen model and its expected gain ([template](https://arxiv.org/abs/2311.18807) [S]), then open the sealed regions. Pass = better in at least 7 of 8. If the gain falls by more than half, the search learned luck.

**What to expect (my judgement).** With the total known, or a quarter of the counties known, our better methods tie, so there is little to find. The room is in hidden whole years and in *where* a disaster struck hardest. A failed exam is likely, and useful.

**After that:** train a small network on widely varied simulated histories. They are cheap: our England tuning made 168,000 in minutes (from file times). **Larger version:** 25 searches of 2,000 candidates with Sonnet cost about $2,500, plus $50 to $100 for cards. Only worth it with more regions.

## Not found or not reachable
- No LLM-driven search on historical population. One [US draft](https://conference.nber.org/conf_papers/f205037/f205037.pdf) fills 1960s county child counts with a small network; it is marked "do not cite", so no figures here.
- openreview.net was blocked; I used arXiv versions instead.
- No published dollar cost for FunSearch, AlphaEvolve or ERA.
- Nothing was tested on the owner's card. Many 2026 papers are preprints.
- Luck table: simulated in the cloud container, run_8jgaep5svwhzey42brmvnst5ey.
