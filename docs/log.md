# What we tried and learned

One or two lines each. Newest first. Numbers and details are behind the links.

## Did not help, do not repeat without a new reason
- **28 Dec 2026: births, deaths and moves** as a yearly simulation. No better than steady growth with a list of great disasters. [Test](../research/simulation/README.md)
- **28 Dec 2026: lists of plague outbreaks and battles, summer weather, wages** as clues for the years between two counts. No gain. The lists say where something was written down, not how many died. [Test](../research/simulation/README.md)
- **28 Dec 2026: carrying disasters on into where people lived.** Makes hidden counts a little worse the longer it lasts.
- **26 Dec 2026: a statistical map model, formulas invented by an AI, a neural network.** The first two tie with the simple rule, the third fails at the plague. [Experiments](../research/README.md)
- **26 Dec 2026: one AI per person.** AI peasants react wrongly to several things, and it is far too expensive. [Experiments](../research/README.md)
- **26 Dec 2026: soil and towns as clues for villages without a count**, Low Countries around 1470. No gain. [Map of 1470](../research/map_1470/README.md)

## Learned
- **28 Dec 2026: our hearths of Naples "around 1595" are those of 1561.** Mazzella (1601, page 324) prints them without a year. Beloch (1888, pages 9 and 12) prints the same twelve numbers and the same total, 483,468, for 1561, and other numbers for 1595 (total 550,090). The Handwörterbuch der Staatswissenschaften (1909, page 893) also has 483,468 for 1561. The open map now has both years. The full map (`research/atlas/data_new.py`) still says 1595.
- **28 Dec 2026: every tool that we tried works in the cloud, except Consensus** (free searches used up; OpenAlex works). Work on the PC was not tried. `check_repo.py --strict` finds only 13 of the 30 scripts tied to the old machine. [Table](workplace.md)
- **Old counts bring almost all of the gain, our rule little.** Copying the closest count gives 10.3 % in the wrong region, our rule 9.7 %, HYDE 14.4 %. So a new source is worth more than a better formula.
- **AI models know many of these tables by heart.** They cannot be tested on public counts.
- **AI helpers copy old tables well, but not perfectly:** 827 of 839 numbers right, 11 of the 12 mistakes came from empty cells. So every table needs its printed total. [Check](number-check.md)
- **Compare totals before you trust a new rule.** The first version with disasters gave Italy 15.9 million people in 1347, although its test scores were fine.

## Sites that we do not fetch with a program
They refuse it, or their terms do not allow it. Ask jaksy9 to download by hand.

DANS and DataverseNL, public.yoda.uu.nl, books.openedition.org, persee.fr, gallica.bnf.fr, pure.rug.nl, the Leiden repository, dhi.ac.uk, d-scholarship.pitt.edu, library.hungaricana.hu, arcanum.com, gistahungarorum.abtk.hu, doria.fi, hiski.genealogia.fi, journals.library.wales, hls-dhs-dss.ch, localpopulationstudies.org.uk, tandfonline.com, nature.com, hathitrust.org, populstat.info, pub.epsilon.slu.se. Never use dokumen.pub, it hosts unauthorised copies.

Also without success: geo.public.data.uu.nl and skanderupsognshistorie.dk refuse programs, zenodo.org refuses the cloud machine, webshop.it.nrw.de and opus.bibliothek.uni-augsburg.de break the connection, and the pages of figshare.com do not open (its programming interface does). Harvard Dataverse was closed until the week of 4 January 2027.
