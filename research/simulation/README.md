# Does a simulation help between two counts?

28 December 2026. Made with an AI model, Claude. No historian has checked it.

**Question.** We know a number for one year and for a later year. Can births, deaths and moves, guided by clues of the time, tell us what happened in between? We agreed beforehand to drop the simulation if it does not beat a simple rule.

**Answer.** No. What helps is much simpler: steady growth, plus a short list of great disasters with rough losses. That is now part of the [open map](../../open_map/README.md).

## How we tested
We took places with three or more numbers between 1290 and 1815, hid the middle one, and worked it out from the numbers before and after. Miss 0.10 means about 10 % off.

## 1. Clues alone do not help
| Clue | Miss before | Miss with the clue |
|---|---:|---:|
| 6,929 plague outbreaks, within 40 to 300 km | 0.131 | 0.131 to 0.164 |
| 4,528 battles and sieges, within 40 to 300 km | 0.131 | 0.132 to 0.136 |
| Dry summers, wet summers, cold summers, real wages | no gain in any version | |

709 hidden numbers, one country always left out when the strength of the clue was set. When we only ask which places of the same country lost more than others, the best version of the plague list gives 0.085 instead of 0.088, and that of the battles 0.087. The lists say where something was written down, not how many people died.

## 2. The great disasters help
The largest misses sit at a few events: the Black Death, the Thirty Years' War, the plagues of 1630 and 1656, the famine of 1740 in Ireland. So we wrote down their losses from books and put them in as steps. The losses were not tuned.

| Hidden numbers | How many | Straight line | Map before | With great disasters | Losses made to fit |
|---|---:|---:|---:|---:|---:|
| England, counties in 1377 | 39 | 0.608 | 0.227 | 0.210 | 0.198 |
| German territories | 17 | 0.531 | 0.506 | 0.290 | 0.292 |
| Ireland, houses by county | 96 | 0.086 | 0.086 | 0.076 | 0.071 |
| Italian states | 21 | 0.130 | 0.123 | 0.093 | 0.091 |
| England, total | 9 | 0.156 | 0.156 | 0.112 | 0.110 |
| Germany, total | 18 | 0.054 | 0.054 | 0.038 | 0.040 |
| North and centre of Italy, total by decade | 42 | 0.086 | 0.086 | 0.059 | 0.062 |
| Tuscany, total by decade | 42 | 0.085 | 0.085 | 0.067 | 0.067 |
| **Mean of the eight** | 284 | **0.217** | **0.165** | **0.118** | **0.117** |

"Map before" also knows the total of the country.

![England and Wales, Italy and Germany from 1300 to 1800](great_disasters.png)

Our map with its range, and HYDE 3.5. HYDE has one number per century before 1700. We drew straight lines between them, so its Black Death takes a hundred years.

**Losses made to fit.** With the losses as they stand in the books, some places would have been far too full just before the disaster: Italy would have had 15.9 million people in 1347, up from 12.5 million in 1300. The reason is that the number of 1400 leaves no room for so many deaths. So the loss and the growth now both give way, each by as much as it is uncertain. The Black Death takes 31 % on average instead of 40 % in the regions that were struck hard, and Italy has 14.4 million in 1347, which is probably still too many. The result is as close as before (last column). The map uses this version.

## 3. Births, moves and wages on top add nothing
- **Recovery.** More births, and people moving into empty land, should make up a loss faster. Every half-life from 15 to 200 years made the result worse than no recovery at all. A catch-up that starts only after the disaster gives 0.117 instead of 0.118: no real difference.
- **Wages** on top of the disasters: better for one of four groups of countries, worse for three.

This fits our experiments of [26 December](../README.md): what limits us is information, not the cleverness of the model.

## 4. Where people lived does not change
On 34 hidden counts between the centuries, the map puts 9.3 % of the people into the wrong region, with and without the disasters. The gain is in how many people there were, not in where they lived. If the losses are carried on for centuries without fading, the map gets worse (9.4 % instead of 8.8 % on all hidden counts of Europe). So the numbers at the full centuries stay as they were.

## What to keep in mind
- **This was not a blind test.** We had seen the largest misses before we wrote the list. That is why the losses are flat numbers for whole areas.
- **Some of the evidence is shared.** The map of losses in the Thirty Years' War (Franz) rests partly on the same lists as our German numbers, and the loss of 1741 in Ireland partly on the same lists of hearths. The totals of Italy and Germany are reconstructions by historians who knew the disasters. For Poland both come from the same author, so Poland is not in the test.
- **The list is short.** No usable number was found for Denmark 1657 to 1660, Russia around 1600, Ukraine, Hungary under the Ottomans, Sardinia and Genoa. East Asia is missing.
- The lists of outbreaks and battles have gaps of their own.

## Sources
- List of disasters with sources: [open_map/disasters.csv](../../open_map/disasters.csv)
- Plague outbreaks: Büntgen and Ginzler, [EnviDat](https://doi.org/10.16904/envidat.181), Open Database Licence
- Battles and sieges: Wikidata, CC0
- Dry and wet summers: Old World Drought Atlas, [Cook and others 2015](https://doi.org/10.1126/sciadv.1500561)
- Summer temperature: [Luterbacher and others 2016](https://doi.org/10.1088/1748-9326/11/2/024001)
- Wages of labourers and craftsmen in European cities: R. Allen, Global Price and Income History Group

Several of the hidden numbers come from tables that may not be passed on, so they are not here. The files with the clues are not here either.
