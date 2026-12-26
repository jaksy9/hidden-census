# Groups instead of single persons

Searched 25 Dec 2026. Marks: **[text]** = not read cover to cover, but the numbers come from the paper's or page's own text; **[abstract]** = summary only. "My sum" = my arithmetic.

## Short answer
- **Use the village (hamlet, parish, mura) as the main unit, stored as counts by age, sex and marriage.** Published work agrees with our test: this equals person-by-person for births, deaths and marriage.
- **It stops being equal in three cases: tiny places, contagion, and networks.** Our test covers only the first. It *imposed* the plague's death share; it did not let plague spread.
- **At village size, groups are not faster than persons** in our own code. Real savings start above about 1,000 people or with coarser age classes.

## 1. Real groups

| Layer | Typical size | Units per million | Source |
|---|---|---|---|
| Household, England 1574-1821 | 4.75 | 210,000 | Laslett, quoted by [Trienekens](https://ugp.rug.nl/ha/article/download/2089/2081/2116) [text] |
| Household, Poland-Lithuania, late 1700s | 4.7 to 6.4; complex households 20% (west) to 66% (one eastern group) | 156,000 to 212,000 | [Szołtysek 2012](https://www.demogr.mpg.de/papers/working/wp-2012-016.pdf) [text] |
| Household, Europe, India, China | about 5 everywhere, under very different rules | 200,000 | [Hajnal](https://www.cambridge.org/core/books/family-forms-in-historic-europe/two-kinds-of-preindustrial-household-formation-system/4FB26592AACB692E6ED8137F53961F49) [introduction only] |
| Japanese village | 440 people, 95 houses of 4.6 (Kai, 1837) | 2,300 | [Honjo 1927](https://repository.kulib.kyoto-u.ac.jp/server/api/core/bitstreams/df26ba8f-f6a0-4558-8e5d-f1dfc5836908/content) [text], my sum |
| Same, followed over time | 238 to 538 | | [Tsuya & Kurosu 2013](https://iussp.org/sites/default/files/event_call_for_papers/IUSSPBusan2013_Tsuya%26Kurosu_ExtendedAbst%28Oct2012REVMarch2013%29.pdf) [text] |
| English settlement | 13,418 places: about 130 people in 1086, 350 in 1290 if places stayed the same | 7,800 / 2,800 | [Goose & Hinde](https://uhra.herts.ac.uk/id/eprint/724/1/900786.pdf), totals from [Broadberry et al. 2011](https://warwick.ac.uk/fac/soc/economics/seminars/seminars/conferences/venice3/programme/english_medieval_population.pdf) [text], my sum |
| Parish, manor (Domesday) | 8,103 parishes, 18,410 manors in 34 counties | about 5,000 / 11,000 | [Moreno-Cruz & Taylor 2020](https://nber.org/system/files/working_papers/w27414/w27414.pdf) [text], rough sum |
| Hundred | 812 in Domesday: 2,100 people in 1086, 5,800 in 1290 | 470 / 170 | [Brookes](https://discovery.ucl.ac.uk/10083822/1/Brookes_Texto_accepted.pdf) [text], my sum |
| Chinese market area | about 18 villages | | [Skinner, summarised](https://escholarship.org/content/qt51x4g3qh/qt51x4g3qh.pdf) [text] |
| Japanese domain | about 300 lords, so roughly 90,000 people each | 11 | [Saito & Sato 2011](https://www.ier.hit-u.ac.jp/Common/publication/DP/DP546.pdf) [text], our province table |
| Chinese county | about 1,350, so 315,000 people in 1850 | 3 | [Watt's count](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/FEDC3DF7A0DF0E40087450E040752FBD/S0021911816001200a.pdf/political-geography-of-empire-chinese-varieties-of-local-government.pdf) [text], my sum |
| Guild | 22 masters (Wels, 1769: 17 guilds, 381 masters) | | [Ehmer 2008](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/5C27A4314BF1CBBE77A79356518C6267/S0020859008003647a.pdf/rural_guilds_and_urbanrural_guild_relations_in_early_modern_central_europe.pdf) [text]; one town |

**Household size hardly varies; household rules do.** The rule (new couple moves out, one heir stays, all sons stay) matters more than the average.

**Nested layers are a loose pattern, not a law.**
- [Hamilton 2007](https://www.unm.edu/%7Erobwal/complex.pdf) [text], 339 hunter-gatherer societies: 4.5, 15.6, 54, 165, 839 people; each layer 3.77 times the last. [Zhou 2004](https://arxiv.org/pdf/cond-mat/0403299) [text] finds about 3.2 to 3.5.
- Against it: ["Dunbar's 150"](https://doi.org/10.1098/rsbl.2021.0158) [text] has error ranges of 4 to 520 or 2 to 336 when recalculated. [Bird 2019](https://carta.anthropogeny.org/node/329850) [abstract] finds weak evidence that forager groups nest at all.
- [Alberti 2014](https://doi.org/10.1371/journal.pone.0091510) [text]: conflict that splits a community becomes likely at about 127 people (122 to 132). It is fitted on one religious group, the Hutterites. Farming villages of 440 show that headmen and courts lift the limit. Do not hard-code it.
- [Tudor towns](https://www.colorado.edu/socialreactors/sites/default/files/attached-files/cesaretti_et_al_2020.pdf) [text]: tax wealth grows faster than size (power 1.27, but 1.06 to 1.17 with the worst population data). This is about output; it does not give head counts.

### Who decided what

| Matter | Level that decided | Evidence |
|---|---|---|
| Marriage, births | Household, mostly parents. The state set limits | [China: parents arranged marriages](https://escholarship.org/content/qt0bt032g6/qt0bt032g6.pdf?t=krnlac) [text] |
| Splitting household or land | Household, inside state or lord's rules | [Japan 1673](https://www.cambridge.org/core/journals/journal-of-economic-history/article/abs/japanese-village-in-the-seventeenth-century/96AD09F0210E4260E927694619C10152): no splitting of holdings of 10 koku or less [footnotes only]. [Qing banner farms](https://www.cambridge.org/core/journals/continuity-and-change/article/headship-succession-and-household-division-in-three-chinese-banner-serf-populations-17891909/65A2DD6526F1988A5CBF995AD5B0CDE4): state favoured late splitting [abstract] |
| Moving away | Person or household; the lord could only make it dearer | [Essex serfs](https://www.cambridge.org/core/product/FEE7266397005ACF06410A59D9CB33AD/core-reader): after 1349 orders to return mostly failed [text] |
| Fields, commons, newcomers | Village or manor court, led by richer tenants | [English bylaws](https://cambridge.org/core/services/aop-cambridge-core/content/view/B54CAEE9A3B92A11CF7629BC90EC129A/9781009311830c4_144-175.pdf/manorial_officeholding_and_village_governance_misconduct_and_landscape_control.pdf) [text] |
| Tax | State or domain set it; the *village* owed it and divided it | [Japan](https://laits.utexas.edu/~mr56267/HIST_341K/Kinsei_pages/Tokugawa_Villages.html) [text]; hundred courts in England |
| Soldiers | State set the number; village or farm group chose the man | [Russian commune](https://www.cambridge.org/core/journals/slavic-review/article/abs/mir-and-the-military-draft/5AD0E031005CA8DB5DFD5E3CFA8AC906) [extract]; [Sweden, usually four farms per soldier](https://en.wikipedia.org/wiki/Allotment_system) |
| Grain stores | County in Qing China, under provincial targets; about 30 million shi around 1750, up to 45 million recorded in the 1790s | [Will & Wong](https://library.oapen.org/bitstream/id/81b4313b-b6d2-4630-87db-f2cc9d726b7e/9780472901821.pdf) [first chapters] |
| Hunger relief | Parish in England from 1598-1601 | [London Lives](https://londonlives.org/static/PoorLawOverview.jsp) [text] |
| Plague | Household hit first; village or town could close itself | [Eyam](https://doi.org/10.1098/rspb.2016.0618) [text] |

So three levels decide: **household** (marry, split, move), **village** (fields, tax shares, who is taken in), **district or state** (tax total, soldiers, grain stores).

## 2. Ways to simulate groups

| Method | Same as person by person when | Differs when | Cost |
|---|---|---|---|
| **Counts with random draws** (cohort or matrix) | Everyone in a class has the same chances | Tiny places; contagion; lasting personal differences | Depends on number of classes, not people |
| **Averages or equations** | 10,000+ people | No chance, so no dying out | Almost nothing |
| **Super-individuals** (one agent stands for many; [Scheffer 1995](http://www.sciencedirect.com/science/article/pii/030438009400055M), title only) | One stands for about 10 or fewer | Above that, and in space: a whole block dies at once | [Parry & Evans 2008](https://eprints.whiterose.ac.uk/id/eprint/4129/1/evansa1.pdf) [text]: 100 to 300 times faster at 10 to 100 per agent, but wrong at most scales |
| **Household agents** ([Anasazi](https://jasss.soc.surrey.ac.uk/12/4/13.html), [MedLand](https://cmbarton.github.io/assets/papers/Barton_et_al._-_2012_-_Looking_for_the_future_in_the_past.pdf), [Village](https://jasss.soc.surrey.ac.uk/16/4/4/4.pdf)) | Land and food are local | | Used for one valley or 1,800 km², not countries |
| **Linked areas** (metapopulation) | Timing of spread | Size of epidemic, see below | Low |
| **Zoom-in hybrid** | Switch comes late | Switch comes early | [Hunter 2020](https://jasss.soc.surrey.ac.uk/23/4/14.html) [text]: 26% time saved with equal epidemic size but different duration; 38% with both off; 3% with both equal |
| **Equation-free** (short bursts of agents, then jump ahead) | A few slow numbers describe everything | Sudden shocks (my judgement) | [Liu 2014](https://arxiv.org/html/1404.7199) [text]: agents ran on 20% of space and 10% of time, but no error figure |

**Household models may explain less than they seem to.** Janssen rebuilt Artificial Anasazi: farmland capacity alone fitted only 10% to 50% worse than the full household model. Village did not reproduce the emptying of its region around 1280.

## 3. Published comparisons

**Agree with our test**
- [Statistics Norway 2023](https://www.ssb.no/en/befolkning/befolkningsframskrivinger/artikler/moving-beyond-expectations/_/attachment/inline/ecba9996-236c-48f3-bd0a-09161372d592:dd0714b574ab95f99c338d357257557dee816a81/DP999_web.pdf) [text]: persons against cohorts for the whole country. Gap at most 0.025% nationally, 0.36% for any of 356 municipalities in 2050 (mean of 1,000 runs). Cost: 24 hours on 40 cores, 20 TB.
- [Bryant et al. 2024](https://arxiv.org/html/2406.15514v1) [text]: chance strongly shapes a population of 100, much less at 1,000, negligibly at 10,000.
- [White 2017](https://www.jasss.org/20/4/9.html) [text]: closed groups need 40 to 140 people to last 400 years in 95% of runs. So dying hamlets are real, not a bug.

**Warn us**

| Study | Persons | Groups |
|---|---|---|
| [Brook 2000](https://ecologyandsociety.org/vol4/iss1/art6/main.html) [text], extinction risk of one life history | 14 to 15% | 1.6 to 2.4%; 13% once only females limit births |
| [Rahmandad & Sterman 2008](https://www.mit.edu/~jsterman/Rahmandad-Sterman070906.pdf) [text], 200 people, epidemic peak | 29% full mixing, 18% small world, 9% neighbours only | 27% |
| Same, share ever infected | 97% / 92% / 65% | 98% |
| [Ajelli 2010](https://doi.org/10.1186/1471-2334-10-190) [text], flu in Italy, 57 million persons against 39 areas | 26% (R0 1.5), 49% (R0 2.3) | 36%, 56%; peak only 2 to 4 days apart |
| [Zachreson 2022](https://doi.org/10.1098/rsos.211919) [text], Australia | | Peak far too high until two corrections were added |

R0 = people infected by one case at the start. The old draft had Ajelli's two columns swapped.

**Refitting hides the error.** Rahmandad's equations matched again after fitting, but in the neighbours-only case with R0 of 1.6 instead of 4.1. The curve was right and the cause wrong.

**When do households matter?** [Pellis 2020](https://doi.org/10.1038/s41467-019-14229-4) [text]: for 5% accuracy, include them if the share of housemates infected exceeds 24 × R0 − 10 (38% at R0 = 2). In Eyam (37% of 689 died, 210 households) 154 of 256 people in already-hit houses died: 60% (my sum, upper bound, because some caught it outside). Transmission was 56 times stronger inside a house. **So plague needs a household step; ordinary years do not.**

**Our own test, rechecked** (`exp/pvg_summary.csv`)
- Village counts: within about 1% in 8 of 10 cases. Worst: −2.9% (30 people, within noise) and +2.2% (300 people with plague, beyond noise).
- One number per village: 2 to 5% off from 100 people up, but **31 to 37% too high at 30 people**. "2 to 5%" must not be quoted for hamlets.
- Speed of counts against persons: 0.16 times at 30 people, 1.4 at 300, 5 at 3,000. Reason: 90 ages × 2 sexes × 3 states = 540 boxes for 300 people. Five-year ages need 108.
- Not tested: contagion, families moving, resettling empty villages. In real life these last two refill hamlets.

## 4. Recommended set, 1 to 1900 CE

| Group | State | Decides | 5 million | 500 million |
|---|---|---|---:|---:|
| Household *types* inside a village (landed, smallholder, landless, servants), about 4 | Share, land, food in store, family rule | Marry, split, leave | 67,000 | 6.7 million |
| **Village**, about 300 | Counts by age, sex, marriage; fields; stores; tax owed; who owns it | Fields, tax shares, taking in newcomers | 16,700 | 1.7 million |
| Town | As village, plus guild limit and death surplus | Entry, grain buying | about 100 | about 10,000 |
| District, about 5,000 (hundred, market area) | Prices, roads, infection arriving | Trade, relief | 1,000 | 100,000 |
| Region or domain, about 125,000 | Climate, harvest, tax rate, war | Tax, grain stores | 40 | 4,000 |
| State | Borders, wars, law | Soldiers, tax total | 1 to 5 | hundreds |

Sizes are my choice from section 1; towns and states are guesses. Lordship, lineage and guild are *labels* on a village or town, not units.

**Rules**
1. Under about 200 people: simulate persons, which is faster there. Above: counts.
2. Always draw random numbers and track both sexes; keep couples' ages linked (without it our test was 4% too low).
3. Plague: draw houses hit, then people in them. Test this against persons *with real contagion* next.
4. Let empty villages be resettled.
5. Use one-number villages only to search for good settings, then rerun with counts.

**Cost for 1,900 years, one processor core** (my sum from our speeds, constant population, villages of 300; no trade, migration or contagion, so real code will be slower)

| | One run, 5 million | One run, 500 million | 1,000 runs, 500 million |
|---|---:|---:|---:|
| Persons | 5.5 min | 9.2 h | 9,200 core-hours |
| Village counts | 3.9 min | 6.4 h | 6,400 core-hours |
| One number | 2 s | 3 min | 50 core-hours (timing rough) |

Persons for the whole world need about 8 GB of memory. Person-by-person is therefore affordable as a *check*; it is not the bottleneck. Missing data is.

## Not found or blocked
- No study comparing persons, villages and single numbers on the *same* premodern society. Our test seems to be new; I cannot prove it.
- No figures for average lineage size, manor head counts, Chinese household types or guild sizes beyond one town.
- Laslett's own chapter, Hajnal's shares and van Well 2025 (health models) were behind walls. The container's network refused jasss, mit.edu, whiterose and ssb.no; I read them through the web-reading tool. Texts linked by DOI came from PubMed Central through PubMed.
