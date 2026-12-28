# Plan: which theory of states fits best?

Draft of 28 December 2026. Nothing is built. It starts after the China repair and task 3 of the [roadmap](../ROADMAP.md).

**Goal.** A simulation in which states and their people rise, grow and collapse, to find out which theory comes closest to what really happened. It runs on rules for regions and states: no single people, no AI that plays them, no game.

**The test.** Each theory becomes a set of rules in the same program. All start from the same real borders and the same people (our map), and say what the borders look like 100 years later.
- **To set the values** (at most three per theory): the starts 1000, 1100, 1200 and 1300. **Hidden, opened once:** the starts 1400, 1500, 1600 and 1700.
- **Score:** are two regions less than 300 km apart in the same state 100 years later? Each theory runs 200 times and so gives a chance. We square how far it was off, and each pair counts by its people. A state that only changes its name is no miss.

**The simple rule to beat.** Everything stays as it is, except for the usual change: pairs split and pairs join as often as they did from 1000 to 1400. It knows nothing about war, people or land.

| First four theories | Rule in one sentence |
|---|---|
| War makes states ([Turchin 2013](https://doi.org/10.1073/pnas.1308825110)) | constant war makes a state hold together better, and new arms spread by contact |
| Too many elites ([Bennett 2022](https://doi.org/10.1371/journal.pone.0261816)) | the ruling class outgrows its land, until the state breaks up in civil war |
| Shape of the land ([Fernández-Villaverde 2023](https://doi.org/10.1093/qje/qjad003), summary read) | rich plains are easy to unite, mountains keep states apart |
| States age ([Scheffer 2023](https://doi.org/10.1073/pnas.2218834120), summary read) | the risk of an end rises for about 200 years, then stays level |

The people come from our map and are not simulated: births and moves [did not help](log.md).

## Old borders
| We may use | What it has | Rights |
|---|---|---|
| **[Cliopatria](https://doi.org/10.1038/s41597-025-04516-9)**, main source | states of the world, 3400 BCE to 2024 | CC BY 4.0 |
| [Historical Atlas of the Low Countries](https://doi.org/10.34894/BTKFHV), as a check | borders by locality, 1350 to 1800 | CC BY-SA 4.0 |
| [OpenHistoricalMap](https://www.openhistoricalmap.org/copyright), for gaps | the world, unfinished | CC0, parts CC BY or CC BY-SA |

**Not clear yet:** [Abramson, Carter and Ying 2022](https://doi.org/10.7910/DVN/5O3EOW), Europe every five years from 1200 to 1790. The archive is closed until January 2027. **Not to use:** Euratlas (no commercial use), CHGIS for China (may not be passed on), GeaCron (needs a licence), [historical-basemaps](https://github.com/aourednik/historical-basemaps) (open, but names Euratlas and GeaCron among its sources).

Cliopatria shows one version of each border and does not say how sure it is. The small German states are one area there, so pairs inside it do not count.

## Models that exist
| Model | How close it came |
|---|---|
| Turchin 2013, Old World, 1500 BCE to 1500 | explains 65 % of how often a square of 100 km lay in a large state, over whole millennia |
| [Madge 2019](https://arxiv.org/abs/1903.11729), the same model rebuilt | fits where many people lived, not the shape of single states |
| Bennett 2022, same area, with people and elites | 73 % over 3,000 years, but too many small states |
| [Klausen 2023](https://arxiv.org/abs/2305.02153), Europe, rivers and mountains | compared with borders of 1200 to 1790, but not meant to predict them |

**What we would do better.** None of the four starts from the real borders of one year and is scored on a hidden later year. We do, with all theories in one program, with people from old counts, against a simple rule, misses included.

## Steps, one pull request each
1. **Data, score and simple rule**, no simulation. **Stop** if Cliopatria and the second source differ in more pairs than change in a century.
2. **The program** with the first theory.
3. **The other three.** Then rules, values and score are fixed in one commit.
4. **Open the hidden years once** and write it up. **Stop** if no theory has a miss at least 10 % smaller than the simple rule, and smaller in three of the four hidden centuries. We write that down and add no new rules.

After these four, more needs a new OK. **Done when** is in the [roadmap](../ROADMAP.md).

## Weak points
- **Not a blind test:** we and the AI know this history. So no rule may name a state or a place, and everything is fixed before step 4.
- **Our early numbers lean on later counts.** So every theory also runs with only the counts up to its start year, and with land instead of people. A gain that needs later counts does not count.
- **East Asia says little at first:** China's regions have no place in the public files (task 4), and Cliopatria shows few states in Japan and Korea.

## For jaksy9 to decide
1. Europe first, China after task 4? I recommend yes.
2. Are 10 % and three of four centuries the right bar? I recommend yes. It must be fixed before step 1.
