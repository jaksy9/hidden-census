# AI language models as "civilians": can they help rebuild past populations?

Searched 25 Dec 2026. Reading marks: **[full]** = methods and results read; **[part]** = not read in full, but the numbers quoted were checked in the paper's own text; **[abstract]** = not read in full, abstract or summary only.

## Short answer
- **Use the LLM once, before the simulation, as an adviser that fills a rule table for groups. Do not let it play persons during the run.**
- Scale is solved; realism is not. Societies of 10 million to 1 billion agents exist, but the large ones are checked against the LLM itself or not at all, rarely against people.
- An LLM can never be a *blind* guesser of England 1377. It has read about the Black Death.
- Nobody was found who used LLM agents to rebuild a past population number.

## 1. Large LLM societies, 2023 to Dec 2026

| System | Agents and model | Cost or time | Checked against real data? |
|---|---|---|---|
| [Generative Agents, Park 2023](https://arxiv.org/abs/2304.03442) [part] | 25 | 2 game days: several days, thousands of dollars | Judged believable by people, no numbers. Agents came out too polite and cooperative |
| [Project Sid, 2024](https://arxiv.org/abs/2411.00114) [part] | 10 to 1,000+, GPT-4o, in Minecraft | not stated | None. Own "progress" measures |
| [OASIS, Yang 2024](https://arxiv.org/abs/2411.11581) [part] | 1 million, Llama-3-8B, about 1% active per step | up to a week on 24 A100 cards | Spread of posts, about 30% normalised error |
| [AgentSociety, Piao 2025](https://arxiv.org/abs/2502.08691) [part] | 10,000+ | per round: 54,000 calls of about 430 tokens in, 76 out; 8 to 95 minutes | Five case studies. A later test found commuting flows weak (section 3) |
| [AgentTorch archetypes, Chopra 2024](https://arxiv.org/abs/2409.10568) [full] | 8.4 million New Yorkers, GPT-3.5 | **about 400 LLM calls**; 95% less run time than one LLM per agent | Yes: Covid cases and jobs, see below |
| [Light Society, Guan 2025/26](https://arxiv.org/abs/2506.12078) [part] | 1 billion, through a small trained network | not found | No: opinion spread, compared with its own LLM |
| [APS, Zheng 2026](https://arxiv.org/abs/2605.27419) [full] | 10 million, GLM-4-flash | 209,900 calls instead of 80 million; 27 hours instead of 9.6 days | No. The authors say it copies the LLM, not people |
| [S²-MAS, Li 2026](https://arxiv.org/abs/2610.27746) [part] | 12 million households (500 million personas), small trained models | 24 million choices in 4 hours on 14 data-centre cards | Yes: 74.6% of survey answers right, only 2.8 points above always guessing the commonest answer |

**The most useful result is AgentTorch.** With the same query budget, squared error for unemployment was 24.6 for group types, 41.1 for hand-written rules and 57.0 for 300 individual LLM agents scaled up. Covering the whole population mattered more than giving each person a mind. Limits: one city, one epidemic, and the authors themselves warn that the LLM may already know the outcome.

## 2. Making it affordable

| Method | Evidence | Catch |
|---|---|---|
| One call per group type | AgentTorch: 400 calls for 8.4 million | Differences inside a group are lost; ask several times per type |
| Lookup table made beforehand | [GenWorld, 2026](https://arxiv.org/abs/2606.27650) [part]: 196,608 residents, no LLM during the run, 1.85 million lookups per second | Table never compared with fresh LLM answers |
| Fit a tiny rule (2 to 12 numbers) | [Itkin 2026](https://arxiv.org/abs/2608.11215) [full]: 3,000 to 6,000 answers for $0.44 to $0.67, then any population size on a laptop | Works when everyone reacts to one shared signal (price, harvest). Fails when people react to neighbours, unless communities are modelled as blocks. Single author, not peer reviewed |
| Train a small network | Light Society: share of changed opinions 2.5 to 19 percentage points off its LLM | High accuracy per answer does not mean right totals. Pick by totals |
| Ask samples, spread to similar agents, audit | APS: distribution distance (0 = same) 0.062 at 1 million, 0.094 at 10 million | 381 times fewer calls, but errors grow with size |
| Established movement rules, small model only for scoring | [CityBehavEx, 2026](https://arxiv.org/abs/2607.12086) [part]: 500 agents for 7 days in 2.5 minutes, against 78 to 84 hours for LLM simulators, and closer to real data on most measures | Fast card (RTX 5090) |

**On a 6 GB card (RTX 2060).** [One host](https://www.databasemart.com/blog/ollama-gpu-benchmark-rtx2060) measured 36 to 50 tokens per second for 3-billion models and mostly 7 to 9 for 7- to 8-billion ones. [Another site](https://llm-benchmark.de/gpu/nvidia-geforce-rtx-2060) lists 106 tokens per second for Qwen2.5-3B alone and 260 with ten requests at once, reading 9,250 per second; but that machine has *two* cards, so treat it as an upper limit.

**My calculation for England, 1086 to 1801** (2.86 billion person-years, interpolated from the vault's county table). Assumed: 500 tokens in and 10 out per decision, 3 to 11 decisions per second at home, $0.000075 per call online (the vault's December price for the smallest Claude model, and what APS's bills work out to).

| Who decides once a year | Decisions | Online | At home | 1,000 calibration runs, online |
|---|---:|---:|---:|---:|
| Every person | 2.86 billion | $215,000 | 8 to 30 years | $215 million |
| Every household (4.75 people assumed) | 602 million | $45,000 | 2 to 6 years | $45 million |
| 10,000 village councils (assumed) | 7.2 million | $540 | 8 to 28 days | $540,000 |
| 39 counties × 12 group types | 335,000 | $25 | 9 to 31 hours | $25,000 |
| **Rule table: 5 decisions × 2,000 situations × 30 answers** | 300,000 | **$22** | 8 to 28 hours | **$22, made once** |

The last column decides it. Fitting to data needs thousands of runs, and only the table is free to reuse. It is also small enough to make with a strong model: at 50 times the price it costs about $1,100.

## 3. How human are they?

**General benchmarks**
- [SimBench, ICLR 2026](https://arxiv.org/abs/2510.17516) [part]: 20 data sets, 45 models. Best score **40.8 of 100**; most models under 20, ten worse than random. Bigger is better, and longer reasoning did not help. So a 3-billion model at home is a poor teacher.
- [SILICA, 2026](https://arxiv.org/abs/2608.28182) [part]: 12 open models, 9,115 runs on one consumer card. First moves often look human, later development does not: 0 of 12 fell in the human range of cooperation. A simple old rule copied the human decline that 10 of 11 LLMs missed. Swapping the order of two options moved one model by 58 points.
- [REFLEX, 2026](https://arxiv.org/abs/2611.28854) [part]: asked directly *which way* an effect goes, the best model scored 0.85 (scale −1 to 1). Made to act it out as agents, **0.45**. Long chains of cause did worse. **So ask it as an expert, do not make it play.**

**Known failures**

| Failure | Number |
|---|---|
| Too rational | GPT-4o's choices follow pure expected value at 0.94, people's at 0.48 ([Liu 2025](https://arxiv.org/abs/2406.17055) [part]). Two-hour interviews with 1,052 people raised survey accuracy from 60% to 73% (people agree with themselves 80%) but did not cure this ([Park 2024, revised](https://arxiv.org/abs/2411.10109) [part]) |
| Too uniform | Spread between persons 0.069 against 0.170 in people, although the group average looked right ([de Arruda 2026](https://arxiv.org/abs/2606.30454) [part]) |
| Western | Likeness to people falls with cultural distance from the US, r = −0.70 ([Atari 2023](https://coevolution.fas.harvard.edu/sites/projects.iq.harvard.edu/files/culture_cognition_coevol_lab/files/which_humans_09222023.pdf) [abstract]). The most accurate tuned model kept 11% of the real spread for Nigeria, 70 to 87% for Western countries ([Ziaei 2026](https://arxiv.org/abs/2609.25760) [abstract]) |
| Sees through the experiment | Recognised in 65% of cases; 91% of studies break at least one validity rule; five effects re-run under stricter rules often vanished or reversed ([Zhou 2026](https://arxiv.org/abs/2509.18052) [part]) |

A 2025 review also names testing as the unsolved core problem ([Larooij](https://doi.org/10.1007/s10462-025-11412-6) [abstract]).

## 4. Historical minds

| Model | Text used | Size |
|---|---|---|
| [TypewriterLM](https://arxiv.org/abs/2606.02991) (EMNLP 2026) [part] | 1700 to 1913, 54 billion tokens, mostly Harvard's books | 7.2 billion |
| [Talkie-1930](https://talkie-lm.com/) [abstract] | before 1931, 260 billion tokens | 13 billion |
| [Ranke-4B](https://github.com/DGoettlich/history-llms/blob/main/ranke-4b/prerelease_notes.md) [abstract] | ends 1913 to 1946, 80 billion tokens; about 2,100 GPU-hours per version | 4 billion |
| [Lüshi-1840](https://arxiv.org/abs/2610.16201) [abstract] | Chinese before 1840 | 1 billion |
| [Ming Vintage](https://github.com/Beltran12138/awesome-vintage-llms) [abstract] | Chinese before 1424; 19% of texts carry a later editorial layer | 0.03 billion |

- **They leak.** Talkie knows about the UN and the division of Germany.
- **They know little.** TypewriterLM recalled 6% of past events under strict scoring, Talkie 35%.
- **Modern models can act the part, not think it.** On [Chronologic](https://arxiv.org/abs/2609.23178) [part] (English contexts 1831 to 1930), new commercial models pass 90% on knowledge but peak at 72% on writing in context, and no model is good enough yet to read period attitudes from its probabilities. Example texts in the prompt do not fix the style ([Underwood 2025](https://arxiv.org/abs/2505.00030) [abstract]).
- **They are not reliable reference works.** On expert questions from the Seshat history database the best of seven models reached 46%; guessing gives 25% ([HiST-LLM, 2024](https://csh.ac.at/news/can-chatgpt-pass-a-phd-level-history-test/) [abstract]).
- **Peasants did not write.** These collections hold what was printed, so they lean to literate voices (my reading). I found no test of any model against measured peasant behaviour, such as marriage age, flight from plague or grain storage.

## 5. Leakage: the model knows the answer
- **Telling it to forget fails.** GPT-4o recalled US unemployment to within 0.03 points despite made-up cut-off dates. From masked company calls it still named the largest firms in over 85% of cases ([Lopez-Lira 2025](https://arxiv.org/abs/2504.14765) [part]).
- **Repeated masking helps** for short news: recognition fell from 11.3% to 0.11% after up to nine rounds ([Engelberg 2026](https://arxiv.org/abs/2612.05165) [part]). Exact numbers alone can give a case away.
- **It can be measured:** ask with only name and date, and see whether errors are smaller where recall is strong ([Gao 2026](https://arxiv.org/abs/2512.23847) [abstract]).
- **It knows more than it says.** Simple models read county statistics from the inner state of LLMs better than from their answers ([Bank of England, 2025](https://arxiv.org/abs/2505.08662) [abstract]).
- [WarAgent](https://arxiv.org/abs/2311.17227) [part] replayed 1914 with renamed countries. Masking alone is weak evidence for so famous an event.
- **Time-locked models do not rescue us.** A 1913 or 1840 model has also read about 1348 (my reasoning). They would only be blind for events after their cut-off, such as the 1918 influenza.

**Rules for our bench**
1. The LLM sees only an abstract situation: "food for 7 months, a third of neighbours dead, empty land one day away". No place, year, ruler or real number.
2. A second LLM tries to name place and century. Reword until it is at chance.
3. Placebo: shuffle county labels, move the plague by 60 years, or invent a world. Answers must follow the prompt, not history.
4. Ask it outright for all 39 counties in 1377 and publish that score as "encyclopedia, not blind".
5. The plague itself comes from data and is given to **every** method.

## 6. Demography, migration, disease, archaeology
- **Movement:** in Paris and Shanghai, an LLM simulator with a plain gravity rule (attraction by size and distance) matched visits over space and time better than one where the LLM picked destinations, though the second did better on trip lengths; flows between places were weak in both ([Santos 2026](https://arxiv.org/abs/2606.13835) [part]). For real migration flows, LLM help gave mixed results with monthly errors of 17 to 41% ([Hindman 2026](https://arxiv.org/abs/2610.07208) [abstract]).
- **Epidemics:** quarantine choices resembled a human game, but naming a country did not change behaviour; attitudes had to be written in ([Epi-LLM, 2026](https://arxiv.org/abs/2606.02867) [abstract]). In three US cities the averages were right and the variation too narrow ([Liu 2026](https://consensus.app/papers/details/w:5c062d98-2340-48f6-baa6-71faabd34520/) [abstract]).
- **Fertility:** one study of Chinese policy, 2005 to 2025, whose birth results were unstable in a small population ([Guan 2026](https://consensus.app/papers/details/w:ca30982d-8068-4554-9f26-60594da1f603/) [abstract]).
- **Archaeology:** ten agents at a [Pompeian dinner](https://arxiv.org/abs/2609.38113) and [scripted dialogue](https://arxiv.org/abs/2611.11212) [both abstract]. Judged plausible, no population numbers.
- **Famine:** nothing found.

## 7. Decision: person, group or not at all

| Level | Verdict | Why |
|---|---|---|
| **LLM per person** | **No** for population numbers. Fine later for a few dozen named people in stories | $215,000 per run and no calibration; too uniform and too rational; no peasant data to check it with; our data are county totals, which cannot show whether single minds were right |
| **LLM per group, live** (village council, county × type) | Only as an **experiment** | $25 to $540 per run is affordable. Worth it where a new situation has no rule, such as lords and tenants bargaining after a plague |
| **LLM per group, beforehand** (rule table) | **Yes, best version** | About $22, repeatable, can be calibrated and inspected |
| **No LLM** | Harvest yields, death rates, plague spread, distances, carrying capacity, birth rates where parish registers exist | Measured values or old rules exist and did better in two of the tests above |

**How to build it**
1. Choose about five decisions: move away, marry now or wait, eat or keep the seed grain, flee sickness, take empty land.
2. Ask a strong model *as an expert* for a probability **range** per group type and situation, with several wordings and at least two model families.
3. Fit a 2- to 12-number rule per decision. Treat it as a starting belief with wide error bars and let the known populations correct it. A related method for medical models reached the same accuracy with far fewer labelled cases ([AutoElicit, ICML 2025](https://arxiv.org/abs/2411.17284) [abstract]).
4. Test three versions on hidden years: values from historians, LLM table, no prior knowledge. **Keep the LLM only if it lowers the error.** With the national total known, a straight line is already 14 to 16% off in a typical county for 1377, so there is little to win; the better chance is where counts are missing.

## Coverage
Not found: any LLM reconstruction of historical population, any famine study, any test on measured pre-modern behaviour. Most papers from 2026 are preprints. Costs in section 2 are my arithmetic, not measurements; the speed on the owner's own card is untested. Searches included Consensus, which asks for this line: "Upgrade to Consensus Pro to include more data like study design and key takeaways for every result.: https://consensus.app/pricing/?utm_source=claude_desktop"
