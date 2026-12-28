# Plan: which theory of states fits best?

Draft of 28 December 2026. Nothing is built. It starts when the [mistakes in the China numbers](../open_map/README.md#what-is-weak) are repaired (under way) and task 3 of the [roadmap](../ROADMAP.md) is done.

**Goal.** A simulation in which states and their people rise, grow and collapse, to find out which theory comes closest to what really happened. With rules: no single people, no AI that plays them, no game.

**The test.** Each theory becomes a set of rules in one program. All start from the same real borders and people (our map) and say what the world looks like 100 years later.
- **To set the values** (at most three per theory): the starts 1000 to 1300. **Hidden, opened once:** the starts 1400 to 1700.
- **Borders decide.** Are two regions less than 300 km apart in the same state 100 years later? Each theory runs 200 times and so gives a chance. We square how far it was off, and each pair counts by its people in the start year. A new name for the same state is no miss.
- **People are shown beside it:** how many are in the wrong region, where our map has a count within 60 years.

**The simple rule to beat.** Everything stays as it is, except for the usual change: pairs split and join as often as from 1000 to 1400, and every region keeps its share of the people.

| First four theories | Rule in one sentence |
|---|---|
| War makes states ([Turchin 2013](https://doi.org/10.1073/pnas.1308825110)) | constant war makes a state hold together better, and new arms spread by contact |
| Too many elites ([Bennett 2022](https://doi.org/10.1371/journal.pone.0261816)) | the ruling class outgrows its land, until the state breaks up in civil war |
| Shape of the land ([Fernández-Villaverde 2023](https://doi.org/10.1093/qje/qjad003), summary read) | rich plains are easy to unite, mountains keep states apart |
| States age ([Scheffer 2023](https://doi.org/10.1073/pnas.2218834120), summary read) | the risk of an end rises for about 200 years, then stays level |

In all four, people grow steadily, and war and collapse cost lives. Yearly births and moves [did not help](log.md).

## Old borders
- **We may use:** [Cliopatria](https://doi.org/10.1038/s41597-025-04516-9) as main source (states of the world, 3400 BCE to 2024, CC BY 4.0), [OpenHistoricalMap](https://www.openhistoricalmap.org/copyright) for gaps (unfinished, CC0, parts CC BY or CC BY-SA), and the [Historical Atlas of the Low Countries](https://doi.org/10.34894/BTKFHV) (CC BY-SA 4.0, so far only around 1500).
- **Read the terms first:** [Abramson, Carter and Ying 2022](https://doi.org/10.7910/DVN/5O3EOW), Europe every five years from 1200 to 1790. The archive is closed until January 2027.
- **Not to use:** Euratlas (no commercial use), CHGIS for China (may not be passed on), GeaCron (needs a licence), [historical-basemaps](https://github.com/aourednik/historical-basemaps) (does not say where its borders come from).

## Models that exist
| Model | How close it came |
|---|---|
| Turchin 2013, Old World, 1500 BCE to 1500 | explains 65 % of how often a square of 100 km lay in a large state, over whole millennia |
| [Madge 2019](https://arxiv.org/abs/1903.11729), the same model rebuilt | fits where many people lived, not the shape of single states |
| Bennett 2022, same area, with people and elites | 73 % over 3,000 years, but its Europe after 500 has too few and too large states |
| [Klausen 2023](https://arxiv.org/abs/2305.02153), Europe, rivers and mountains | compared with borders of 1200 to 1790, but not meant to predict them |

**What we would do better.** None of the four predicts later years that were kept hidden. We do, with all theories in one program and a simple rule to beat, misses included.

## Steps, one pull request each
1. **Data, score and simple rule** for 1000 to 1400, no simulation. If we may use Abramson, compare both sources in 1200, 1300 and 1400. **Stop** if they differ in more pairs than change in a century. If we may not, jaksy9 decides whether one source is enough.
2. **The program** with the first theory.
3. **The other three.** Then rules, values and score are fixed in one commit.
4. **Open the hidden years once** and write it up. **Stop** if no theory has a miss at least 10 % smaller than the simple rule, and smaller in three of the four hidden centuries. Then we add no new rules.

More than these four needs a new OK. **Done when** is in the [roadmap](../ROADMAP.md).

## Weak points
- **Not a blind test.** We and the AI know this history. Before Claude chose the bar (10 %, three of four centuries), it worked out for each century up to 1800 which share of these pairs changes, weighted by people. That is close to the miss of a rule that says nothing changes. No theory was run. So jaksy9 sets the bar, no rule may name a state or a place, and everything is fixed before step 4.
- **The middle of Europe is missing,** from the Netherlands to the north of Italy. Cliopatria draws the Holy Roman Empire as one state at first and in parts from 1260. So pairs inside its borders of 1200 count in no year. Regions without a state do not count either. Cliopatria does not say how sure its borders are.
- **China comes later,** because its regions have no place in the public files (task 4). Cliopatria shows few states in Japan and Korea.
- **Our early numbers know the future.** They lean on later counts and on HYDE. So every theory also runs with land instead of people. If it wins only with our people, we call it possible hindsight.

## For jaksy9 to decide
1. Europe first, China after task 4? I recommend yes.
2. Do borders decide, with the people shown beside them? I recommend yes: our map has few real counts before 1500.
3. Which bar? I propose 10 % and three of four centuries. It must be fixed before step 1.
