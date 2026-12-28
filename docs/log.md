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
- **28 Dec 2026: GitHub blocks the trigger `pull_request_target` in public repositories by default** [since 2 December 2026](https://blog.github.com/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/). Such a run ends at once as "Startup failure". `actionlint` and our tests did not notice it, and such a trigger can only be tried after the merge. So look up GitHub's news before you use one. A setting can allow it, but we do not need it: `check` starts the merge.
- **28 Dec 2026: the full map can be rebuilt from this repository and the private data set,** with the same 11,538 numbers. Three things were missing in the pack of files: six years of HYDE 3.2 and six web pages on Austria (both lay elsewhere in the data set), and three pages of Wikipedia (saved there now, from the public dump of 1 December 2026). One score table of the first night, `nn_scores.csv`, cannot be repeated: nobody wrote down how many invented worlds the network learned from. [How](../research/atlas/README.md#work-it-out-again)
- **28 Dec 2026: every tool that we tried works in the cloud, except Consensus** (free searches used up; OpenAlex works). Work on the PC was not tried. [Table](workplace.md)
- **Old counts bring almost all of the gain, our rule little.** Copying the closest count gives 10.3 % in the wrong region, our rule 9.7 %, HYDE 14.4 %. So a new source is worth more than a better formula.
- **AI models know many of these tables by heart.** They cannot be tested on public counts.
- **AI helpers copy old tables well, but not perfectly:** 827 of 839 numbers right, 11 of the 12 mistakes came from empty cells. So every table needs its printed total. [Check](number-check.md)
- **Compare totals before you trust a new rule.** The first version with disasters gave Italy 15.9 million people in 1347, although its test scores were fine.

## Sites that we do not fetch with a program
They refuse it, or their terms do not allow it. Ask jaksy9 to download by hand.

DANS and DataverseNL, public.yoda.uu.nl, books.openedition.org, persee.fr, gallica.bnf.fr, pure.rug.nl, the Leiden repository, dhi.ac.uk, d-scholarship.pitt.edu, library.hungaricana.hu, arcanum.com, gistahungarorum.abtk.hu, doria.fi, hiski.genealogia.fi, journals.library.wales, hls-dhs-dss.ch, localpopulationstudies.org.uk, tandfonline.com, nature.com, hathitrust.org, populstat.info, pub.epsilon.slu.se. Never use dokumen.pub, it hosts unauthorised copies.

Also without success: geo.public.data.uu.nl and skanderupsognshistorie.dk refuse programs, zenodo.org refuses the cloud machine, webshop.it.nrw.de and opus.bibliothek.uni-augsburg.de break the connection, and the pages of figshare.com do not open (its programming interface does). Harvard Dataverse was closed until the week of 4 January 2027.
