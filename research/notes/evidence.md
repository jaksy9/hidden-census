# Evidence for past populations: clues, test data, AI reading

**How each source was read:** [F] = I read the full text. [P] = full text opened through an extracting tool, sometimes only the first part. [A] = abstract or landing page only. "Own calc." = my arithmetic.

## 1. Clue types

Only the first four rows count people. The rest show change, mostly at low resolution.

| Clue | Where / when | How well it measures people | Open data | Traps |
|---|---|---|---|---|
| Census | mostly after 1750 | near-complete, but transcripts contain errors | section 2 | changed borders, duplicates |
| Tax and hearth lists | Low Countries 1350-1800, England, others | needs a persons-per-hearth factor. The 4.75 used for Domesday is itself called a guess ([Bevan 2012](https://discovery-pp.ucl.ac.uk/1341767/1/1341767_ant0860492.pdf) [P]) | section 2 | the poor go unrecorded; hearths survive when people die ([Roosen & Curtis 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6472643) [P]). Korean registers may hold only 30-50 % of people ([paper](https://accesson.kr/rks/assets/pdf/7705/journal-13-3-89.pdf) [P]) |
| Parish registers | Europe, from the 1500s-1600s | Finland, 177 parishes: 390,000 in 1700, 95 % range 318,000-454,000 (about ±17 %, own calc.); 1696-97 famine -20.6 % [14.8-26.8] ([Voutilainen 2020](https://link.springer.com/article/10.1007/s13524-020-00889-1) [P]) | HisKi (terms not checked) | gaps in crisis years; that model assumes zero net migration |
| City sizes | Europe 700-2000; world | area predicts size: adj. R² 0.81, 173 medieval cities ([Cesaretti 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5051806/) [P]) | section 2 | many values are filled in, not observed |
| Pollen | Europe, 261 sites | direction only: 21 regions around 1350. Authors say no method yet gives absolute numbers ([Izdebski 2022](https://doi.org/10.1038/s41559-021-01652-4) [F]) | its Supplementary Data 2; [LandClim II](https://doi.org/10.1594/PANGAEA.937075), 1° cells | average step 58 years; too few sites in central/northern England and the Low Countries |
| Radiocarbon | world | fails here: 2,000 simulated dates did not reliably show the Black Death; timing 70-130 years off ([Contreras & Meadows 2014](https://dcontreras.netlify.app/publication/contreras-summed-radiocarbon-calibrations-2014/contreras-summed-radiocarbon-calibrations-2014.pdf) [P]) | [p3k14c](https://github.com/people3k/p3k14c), 180,070 dates, CC BY | digs follow research money |
| Tree felling dates | W/C Europe 1250-1699, 54,045 dates | Thirty Years' War: building fell 32 / 41 / 68 % where population loss was <33 / 33-66 / >66 % ([Ljungqvist 2022](https://doi.org/10.3389/fevo.2021.825751) [P]). Lowest 3-4 years after big plague outbreaks ([2018](https://www.repository.cam.ac.uk/handle/1810/303271) [A]) | **Main set is private** (ask the author). Open: [Netherlands](https://doi.org/10.34894/ZWBVSW); [UK, 4,900+ buildings](https://archaeologydataservice.ac.uk/archives/view/vag_dendro/downloads.cfm), ADS terms | also follows grain prices (r = -0.55 per decade); reused timber |
| Church building | Europe 700-1500 | follows felling dates, r = 0.38 (same paper); no population error found | [GitHub](https://github.com/rijpma/cathedrals), ODbL | wealth and faith, not heads |
| Pottery test pits, deserted villages | E. England, 55 villages, 2,000+ pits; Austria | pottery users about 45 % lower after the Black Death ([Lewis 2016](https://www.cambridge.org/core/journals/antiquity/article/disaster-recovery-new-archaeological-evidence-for-the-longterm-impact-of-the-calamitous-fourteenth-century/278BAD8206E24DE2D7C473B135F361EB) [A]) | Austria: [DeVill](https://github.com/thanados-network/devill-metadata), 2,612 sites, CC BY | two broad periods only; fully deserted villages excluded in England |
| Ancient DNA | world, ~2,000 years | "effective size", not heads; under 10 samples only strong contractions show ([HapNe 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10692198) [P]) | PyPI: `hapne`, `ancIBD` | smooths sudden shocks. 275 Cambridgeshire genomes showed no major ancestry change across the Black Death ([Hui 2024](https://doi.org/10.1126/sciadv.adi5903) [A]) |
| Skeletons | world | Neolithic study: 101 of 212 cemeteries usable, growth not significant ([Downey 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4143272) [P]) | in paper | who was buried where |
| Faecal molecules | single lakes, e.g. Cahokia | matches archaeology by eye; no correlation published ([White 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6431169) [P]) | supplement | pigs and sheep hide the human signal, so weak for Europe |
| Lead in ice | Europe-wide, 1100 BCE-800 CE | drops with 2nd-3rd c. plagues ([McConnell 2018](https://doi.org/10.1073/pnas.1721818115) [A]) | not checked | measures mining; no regional detail |
| Coins, metal finds | England | 1,444 coins against Domesday: visual match, no coefficient (Bevan) | Portable Antiquities Scheme (terms not checked) | 99 % from detectorists ([Oksanen & Lewis 2015](https://archaeologydataservice.ac.uk/catalogue/adsdata/arch-1164-1/dissemination/pdf/Volume_30_2015/MSR30_54-59_Oksanen_Lewis.pdf) [P]) |
| LiDAR | Maya lowlands, 95,000 km² | 9.5-16 million, a 1.7x range ([Tulane 2025](https://news.tulane.edu/pr/ancient-maya-population-may-have-topped-16-million-tulane-research-shows) [A]) | not checked | were houses in use at the same time? |
| Wages, prices | England 1250-1870 | wage falls ~0.7 % per 1 % more people, from the Black Death ([Bouscasse et al.](https://eml.berkeley.edu/~jsteinsson/papers/malthus.pdf) [P]). A 10 % wage error means ~14 % population error (own calc.) | not checked | national only; productivity also moves wages |
| Climate | Europe | no robust link to building activity (Ljungqvist 2018, 2022) | not checked | a cause, not a count |
| Place names, field systems, trade | - | **no published error found** | - | use for maps, not numbers |

## 2. Data for the test bench

**Best first additions: Denmark (works today), then the Low Countries (spans shocks).**

| Data | Units and dates | Shock | Licence / access |
|---|---|---|---|
| **[Denmark](https://github.com/christianvedels/A_perfect_storm)**, `Data/Popdata.csv`, 46 MB | 1,659-1,779 parishes; 1787, 1801, 1834, 1840, 1845, 1850, 1860, 1880, 1901 (I counted) | 1825 storm opened a sea channel: +27 % by 1901 ([Vedel](https://arxiv.org/html/2408.00885v1) [P]) | **GitHub, direct.** No licence stated: ask. The total falls 1845-1850 (1.47 to 1.41 million): check for duplicates |
| **[Low Countries](https://doi.org/10.34894/V06QW8)** and [Brabant 1374-1800](https://doi.org/10.34894/4XHQAY) | village lists 1350-1800; 2,000+ known, ~750 used in the study, first batch online; [map links](https://doi.org/10.34894/5LRQHF) | late-medieval slump, Dutch Revolt | CC BY-SA (Brabant: open access). DataverseNL, blocked from our shell |
| [Prussia, iPEHD](https://ifo.de/en/iPEHD) | 308-574 counties, 1816-1901 | 1840s | free, cite and email them; 1.4 MB zip |
| [India](https://warwick.ac.uk/fac/soc/economics/research/centres/cage/data/datasets/03-02-22-indian_district_populations_by_sex_1881_1931) | 389 districts, 1881-1931 | famines, 1918 flu | download link and licence not visible |
| Mexico ([Sellars & Alix-Garcia](https://extranet.sioe.org/uploads/sioe2016/sellars_alix-garcia.pdf) [P]) | 177 districts, ~1570 and ~1650 | mean fall ~70 % | from Gerhard's books; no public file found. Tribute payers, not people |
| China (Cao Shuji) | 266 prefectures, 1820, 1851, 1880, 1910, 1953 | Taiping war | used in [this paper](https://laiwz.github.io/assets/pdfs/taiping_draft.pdf) [P]; no open file found. Estimates, not counts |
| Sweden ([old record](https://researchdata.se/en/catalogue/dataset/snd0910-4)) | parish farm statistics ~1570, 1630, 1690, 1750, 1810; population in Palm's 2000 book | 1690s, 1710s | restricted; new record (10.5878/thkj-dt30) could not be opened. [Tabverk](https://www.umu.se/en/centre-for-demographic-and-ageing-research/infrastructure-at-cedar/open-data/tabverk-on-the-web) 1749-1859 forbids copying into own database |
| France ([ICPSR 48](https://www.icpsr.umich.edu/web/ICPSR/studies/48/CoreTrustSeal)) | départements, every 5 years 1801-1896 | 1870-71 | member institutions |
| Spain ([1787](https://github.com/otoperalias/Lordships); [1860-1930](https://diposit.ub.edu/items/fb54dce5-2895-4c0e-b447-67c7adf71f94/full)) | municipalities; 9,130 fixed units from 1860 | 1808-14 | 1787 on **GitHub**, no licence stated |
| Italy ([Alfani & Percoco](https://www.ehes.org/wp/EHES_106.pdf) [P]) | 35 cities at 50-year steps from 1600, with deaths | 1629-30 plague, median 38 % dead | numbers partly in PDF |
| Black Death cities ([Jedwab et al.](https://conference.nber.org/conf_papers/f88566/f88566.pdf) [P]) | 140 cities; 89 with real percentages | 1347-52 | [Dataverse](https://doi.org/10.7910/DVN/TVBNBA), blocked from our shell |
| [European cities, Buringh](https://doi.org/10.17026/dans-xzy-u62q) | 2,262 places, 700-2000 | all | CC0; gaps are imputed: never score on those |
| [World cities, Reba](https://pmc.ncbi.nlm.nih.gov/articles/PMC4896125/) [P] | 10,353 values; 600+ cities have one value | - | figshare; CC0 for metadata |
| US counties ([openICPSR](https://www.openicpsr.org/openicpsr/project/186141/version/V1/view?type=file)); [US cities](https://github.com/cestastanford/historical-us-city-populations) | 1790-1950; 1790-2010 | frontier | counties: licence not stated; cities on **GitHub** |

- **Germany, Thirty Years' War:** no open regional before/after table found. The best overview, [Pfister & Fertig 2024](https://www.degruyterbrill.com/document/doi/10.1515/ger-2024-0064/html), is paywalled. One study uses 111 cities, 1600-1674, but publishes no file.
- **Finland, Norway:** I found no open parish or municipality table with several dates. **Korea, Peru:** no open regional table with several dates.
- **PyPI:** tools only; I found no population data there.

## 3. AI reading old sources

| Material | Result | Cost |
|---|---|---|
| English letters 1761-1827, 50 pages ([Humphries 2024](https://arxiv.org/html/2411.03340) [P]) | wrong characters: Claude 3.5 7.3 %, Transkribus 8.0 %, both combined 3.0 % | $0.01 / $0.26 / $0.27 per page |
| Same type, [Gemini 3 Pro](https://generativehistory.substack.com/p/gemini-3-solves-handwriting-recognition) (author's blog) [P] | 1.7 % | ~$0.01 |
| Printed US county tables, 37,636 held-out cells ([2025](https://arxiv.org/pdf/2505.11599) [P]) | 95.4 % of cells exact | $0.11, against $6-8 by hand |
| English court rolls, 15th c. Latin ([2025](https://arxiv.org/html/2507.04132v1) [P]) | 2-7 % wrong words, only 4 cases; **AI invented plausible names and dates** | - |
| German 15th-19th c. ([2025](https://arxiv.org/pdf/2503.15195) [P]) | 41 % (Transkribus), 71 % (Claude 3.5), both untrained: unusable | - |
| French censuses 1836-1936 ([Socface](https://arxiv.org/html/2404.18706v2) [P]) | 14.5 %; 76 % of households grouped correctly; ~30 million images planned | 12.5 s per image |
| Quebec parish registers ([2023](https://arxiv.org/abs/2304.14044) [A]) | 2 million pages; 74 % of checked births and deaths valid | - |
| Finnish church records ([2025](https://arxiv.org/html/2506.07960v2) [P]) | 200,000 images, 6.2 million entries; 19 % wrong characters; CC BY data | 60 s per image |

**Price list:** [Transkribus](https://www.transkribus.org/plans) comes to about €0.11-0.30 per handwritten page. One million pages (own calc.): ~$10,000 as raw AI text, ~$110,000 as matched tables (printed originals), $6-8 million by hand. Hand-checking comes on top.

**Plague and famine events**
- Extracting plague places from a 1908 German treatise reached F1 0.88 and added 1,404 records missing from the standard list ([Krauer & Schmid](https://www.medrxiv.org/content/10.1101/2021.04.27.21256212.full.pdf) [P]).
- That standard list (Biraben) shows where historians looked: Paris has 90 outbreaks, Soissons 3, the Low Countries almost none ([Roosen & Curtis 2018](https://wwwnc.cdc.gov/eid/article/24/1/17-0477_article) [P]). Use it as "plague seen", never as "no plague".

**Correcting AI errors:** hand-check a random sample of about 500-3,000 items and subtract the measured bias ([2026 guide](https://arxiv.org/pdf/2606.28063) [P]). For our lists, column totals written by the clerk are a free check.

**Legal limits** (not legal advice)
- EU law: plain copies of public-domain visual works get no new copyright; text mining is allowed unless the owner opts out ([summary](https://enterprise.gov.ie/en/consultations/consultations-files/summary-articles-of-directive-eu-2019-790.pdf) [A]).
- [Matricula](https://data.matricula-online.eu/en/nutzungsbedingungen), a major parish-register site, bans bulk download, scripts and **AI agents**, and allows no commercial use. Ask the dioceses for permission.

## 4. The three clues that add most between known counts

This ranking is my judgement. The planned twin experiment (E7) should test it.

1. **Yearly baptisms and burials (AI-read registers).** The only clue giving births and deaths directly, by place and year. Finland shows the size of the gain: about ±17 % far from a census, even with patchy books. Limit: little before 1550.
2. **Tax and hearth lists (AI-read).** The only medieval source with levels per village. An unknown household factor mostly cancels when we compare regions, and our own test shows a known national total cuts the 1377 error from 79 % to 14-16 %.
3. **Building dates.** The only yearly physical clue with a published dose-response to population loss, and it reaches back to 1250. Limit (own calc.): 4,900 UK buildings over 38 counties and 600 years is about 6 per county per 30 years, so ±40 % chance noise. Use 4-6 large regions, not counties.

**Cheap extra:** English wages, as a yearly national anchor. **Leave out at first:** radiocarbon, DNA, lead, faecal molecules. Pollen is a yes/no check on regions, not a number.

**Not done:** DataverseNL, Harvard Dataverse, IISH and DANS are blocked from our shell; adding them in Settings would unlock the Low Countries, Black Death and Buringh files. One ICPSR page (study 183421) was refused and not retried. The Consensus allowance ran out after one successful search.
