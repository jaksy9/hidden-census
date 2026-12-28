# What we tried and learned

One or two lines each. Newest first. Numbers and details are behind the links.

## Did not help, do not repeat without a new reason
- **28 Dec 2026: these books have no table by region from before 1800 for Italy or Austria**, only totals of whole lands: Serristori 1833, 1839 and 1842, Annuario 1853, Statistica d'Italia 1867, Becher 1841 and 1846, Demian 1804, Hassel 1805, 1823 and 1824.
- **28 Dec 2026: tables that we read and left out.** Austria 1762 (Ficker 1860): no printed total. Italian states about 1770 (Beloch 1888, page 39): the parts add up to 30,000 more than the total. Tuscany 1562 by province (Beloch, page 21): no total. Sardinia 1688 to 1782 (Corridore 1899): 1782 does not add up, and we do not know when the author died.
- **28 Dec 2026: births, deaths and moves** as a yearly simulation. No better than steady growth with a list of great disasters. [Test](../research/simulation/README.md)
- **28 Dec 2026: lists of plague outbreaks and battles, summer weather, wages** as clues for the years between two counts. No gain. The lists say where something was written down, not how many died. [Test](../research/simulation/README.md)
- **28 Dec 2026: carrying disasters on into where people lived.** Makes hidden counts a little worse the longer it lasts.
- **26 Dec 2026: a statistical map model, formulas invented by an AI, a neural network.** The first two tie with the simple rule, the third fails at the plague. [Experiments](../research/README.md)
- **26 Dec 2026: one AI per person.** AI peasants react wrongly to several things, and it is far too expensive. [Experiments](../research/README.md)
- **26 Dec 2026: soil and towns as clues for villages without a count**, Low Countries around 1470. No gain. [Map of 1470](../research/map_1470/README.md)

## Learned
- **28 Dec 2026: read the terms in the book and on its page.** The page of the Swiss statistics office allows free use of Schuler 2023, the book itself only non-commercial use. So the Swiss cantons before 1800 are not on the map yet.
- **28 Dec 2026: compare every old unit with a later count before you place it.** In Milan in 1725, Vigevano and the land beyond the Ticino had less than half of the people of the same names in 1789, so it was not the same land. Alessandria changed its state in 1707, and Novi belonged to Genoa. Then compare the parts with those of the count of 1800: the reviewer found that our old provinces of Naples had other borders than the same provinces in 1800, and a test now looks for that. Read the pages around a table too: Beloch himself calls the hearths of the duchy of Milan in 1542 incomplete or wrong, one page after he prints them.
- **28 Dec 2026: the map held up on 19 counts that it did not know:** 17 of Italy (1505 to 1788) with 5.5 % in the wrong region, HYDE 15.5 %, and Austria 1754 and 1786 with 1.4 and 0.9 %, HYDE 3.4 and 2.1 %. New counts change little where one was near, and a lot in Brescia, Cremona and Apulia around 1500. After the plague of 1656 neighbours in time mislead. [Table](../open_map/README.md#older-counts-for-italy-and-austria)
- **28 Dec 2026: our hearths of Naples "around 1595" are those of 1561.** Mazzella (1601, page 324) prints them without a year. Beloch (1888, pages 9, 12 and 13) prints the same twelve numbers and the same total, 483,468, for 1561, and other numbers for 1595 (total 550,090). The Handwörterbuch der Staatswissenschaften (1909, page 893) also has 483,468 for 1561. The open map now has both years. The full map (`research/atlas/data_new.py`) still says 1595.
- **28 Dec 2026: two mistakes in the China numbers, known and not repaired yet.** Found by the check of random numbers. 44 of the 284 rows dated 1102 are of 1078 to 1085 (the History of the Song gives the older year where it has no newer one). For 1393, 147 of 1,362 counties were placed beside the next county in the book, a guess: Zi Zhou has 3,628 households instead of about 7,400, Chengdu has too many. Do not build on single prefectures of these years before the repair. [Details](../open_map/README.md#what-is-weak)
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
