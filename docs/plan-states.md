# Plan: which theory of states fits best?

Plan of 29 December 2026, nothing is built. It starts when the [China numbers](../open_map/README.md#what-is-weak) are repaired (under way), task 3 of the [roadmap](../ROADMAP.md) is done and the viewer of its task 8 is built.

**Goal.** A simulation in which states and their people rise, grow and collapse, to find out which theory comes closest to what really happened. Rules, no single people, not a game.

**Test.** Each theory becomes a set of rules in one program. All start from the same real borders and people (our map) and say what the world looks like 100 years later. The starts 1000 to 1300 set the values, at most three per theory. **The starts 1400 to 1700 stay hidden and are opened once.**
- **Borders decide.** Are two regions less than 300 km apart in the same state? 200 runs give a chance, and we square how far it was off. Pairs count by their people in the start year. A state is the smallest area that the border file names, not a union. A new name is no miss, and regions without a state do not count.
- **People are shown beside it:** how many are in the wrong region, with a count within 60 years.

**Simple rule to beat.** Everything stays as it is, but pairs split and join as often as from 1000 to 1400, and every region keeps its share of the people.

| Theory | Rule |
|---|---|
| War makes states ([Turchin 2013](https://doi.org/10.1073/pnas.1308825110)) | constant war ties a state together, arms spread by contact |
| Too many elites ([Bennett 2022](https://doi.org/10.1371/journal.pone.0261816)) | the ruling class outgrows its land, until civil war breaks the state |
| Shape of the land ([Fernández-Villaverde 2023](https://doi.org/10.1093/qje/qjad003)\*) | rich plains are easy to unite, mountains keep states apart |
| States age ([Scheffer 2023](https://doi.org/10.1073/pnas.2218834120)\*) | the older a state, the easier it falls, up to about two centuries |

In all four, people grow steadily, and war and collapse cost lives (yearly births and moves [did not help](log.md)). \* Only the summary was read, the paper follows before step 3.

**Old borders.** We may use [Cliopatria](https://doi.org/10.1038/s41597-025-04516-9) (version 0.2.2, the world, CC BY 4.0) and, for gaps, [OpenHistoricalMap](https://www.openhistoricalmap.org/copyright) (unfinished, mostly CC0) and the [Atlas of the Low Countries](https://doi.org/10.34894/BTKFHV) (only around 1500, CC BY-SA 4.0). [Abramson 2022](https://doi.org/10.7910/DVN/5O3EOW) (Europe, 1200 to 1790) has its own terms, which we can read from January 2027. Not to use: Euratlas, CHGIS and GeaCron (their terms), [historical-basemaps](https://github.com/aourednik/historical-basemaps) (names no sources).

**Models that exist.** Turchin explains 65 % of how often a place lay in a large state, over whole millennia. [Rebuilt in 2019](https://arxiv.org/abs/1903.11729), his model did not match the shape of single states. Bennett reaches 73 %, but with too few and too large states in Europe after 500. [Klausen 2023](https://arxiv.org/abs/2305.02153) does not aim to predict borders. Fernández-Villaverde\* says the land alone can explain a united China and a divided Europe. **We would do better:** none of the first four predicts hidden later years. We do, against a simple rule, misses included.

**Steps, one pull request each**
1. Data, score and simple rule for 1000 to 1400. **Stop** if Cliopatria and Abramson differ in more pairs than change in a century. If we may not use Abramson, jaksy9 decides.
2. The program with the first theory.
3. The other three. Then rules, values and score are fixed in one commit.
4. Open the hidden years and write it up. **Stop** if no theory has a miss at least 10 % smaller than the simple rule, and smaller in three of the four hidden centuries. No new rules after that.

**Weak points**
- **Not a blind test.** We and the AI know this history, so no rule may name a state or a place. Before Claude chose the bar in step 4, it saw for each century up to 1800 which share of these pairs changes, close to the miss of the rule "nothing changes". No theory was run. So jaksy9 set it.
- **The middle of Europe is missing.** Cliopatria draws the Holy Roman Empire as one state until 1259, then in parts, so pairs inside its 1200 borders never count. This hurts "Shape of the land" most.
- **Our early numbers know the future,** because they lean on later counts and HYDE. So every theory also runs with land instead of people. A win only with our people may be hindsight.

**Decided by jaksy9** on 29 December 2026: Europe first, China after task 4. Borders decide. The bar in step 4 stands.
