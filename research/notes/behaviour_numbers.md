# How real pre-modern people reacted: measured numbers

Data: `behaviour_numbers.csv` in this folder (242 rows, 54 sources). `effect` starts with the number, then its unit.

**How far to trust a row** (tag at the start of `note`):

| Tag | Rows | Meaning | `read_in_full` |
|---|---|---|---|
| [A] | 14 | I checked it in the paper's raw text | yes |
| [B] | 195 | From the paper's own tables or text, but read out by a fetch tool that can garble columns | yes |
| [C] | 3 | **Abstract or press page only** | no |
| [D] | 22 | Quoted second-hand in another text | no |
| [E] | 8 | Computed here from our Japan province file | no |

"yes" means that the full text was open and the number comes from it. No paper was read cover to cover. The one [B]-style reading that I could compare with raw text (Pfister & Fertig) matched. Compare any [B] number with the original before it goes into a published result.

**Elasticity** = % change in the outcome when the trigger rises 1%. An elasticity of 0.3 means: food +10%, deaths +3%.

## 1. The main numbers

| Reaction | Typical size before about 1820 | Best evidence |
|---|---|---|
| Deaths when food price rises | +0.15 to +0.5, spread over 2-3 years; up to +1.0 in the worst cases | Rouen 0.16-0.36, Friuli 0.45, medieval Winchester tenants 0.25 + 0.24, Württemberg 0.69-0.98 |
| Deaths when real wage rises | -0.1 to -0.5 for countries; parish studies reach -1.1 | Germany -0.41 (then 0.02 after 1815), North Italy -0.18, England -0.08 to -0.10 |
| Births when food price rises | -0.05 to -0.25, **mostly one year later** | Scania -0.05 then -0.14, Rouen poor -0.13, Friuli -0.08 to -0.23 |
| Births when real wage rises | +0.1 to +0.5 | England parishes 0.23-0.50, Germany 0.45, national England 0.12 |
| Marriages when food price rises | -0.1 to -0.75 | Friuli -0.07 to -0.43, Württemberg town -0.75, France -0.61, England -0.11 |
| Marriages when real wage rises | +0.4 to +0.75 | 404 English parishes |

The bands are my reading of the rows, not a published average. Marriage reacts most, births react steadily, and deaths vary most between places and fade with time.

Sources: [Kelly & Ó Gráda deaths](https://www.ucd.ie/t4cms/wp10_26.pdf), [Kelly & Ó Gráda marriages and births](https://www.ucd.ie/economics/t4media/WP11_10.pdf), [Pfister & Fertig](https://doi.org/10.1007/s13524-020-00872-w), [Galloway, Rouen](https://www.patrickgalloway.com/galloway_1986_rouen.pdf), [Fernihough](https://www.ucd.ie/economics/t4media/WP10_37.pdf), [Lee & Anderson](https://u.demog.berkeley.edu/~rlee/papers/Malthus.pdf), [Guinnane & Ogilvie](https://sheilaghogilvie.com/wp-content/uploads/publications/Guinnane-Ogilvie-2008-Yale-WP.pdf) (also quotes Weir 1984), [Scania and Friuli](https://iussp.org/sites/default/files/AllArticles.pdf).

## 2. Four findings that change the design

1. **Hunger works by threshold.** Scania, food price +50%: child deaths +1% in an ordinary year, +44% in a crisis year (adults +5% and +47%). A straight line misses both ([Bengtsson & Broström](https://iussp.org/sites/default/files/AllArticles.pdf)).
2. **The poor do not always suffer more.**
   - Poor worse: landless adults in Scania 1815-65, +13% deaths per +10% price; Eyam plague, 42% of poorer against 26% of richer people died.
   - No clear gap: Scania children 1766-1812 (+9.2% landless, +8.1% landed); Rouen, where the author calls rich and poor nearly the same.
   - Reversed: Estonian farmers' children +12.5%, landless children +3.4%; men with office in Liaoning were hit harder than other men in the 1783-86 famine (odds ratio 2.2).
3. **Families mostly stay.** In Scania 33 of 1,000 families moved per year, over 80% within 15 km. The paper concludes that moving was not what the landless did in bad years ([Dribe](https://lup.lub.lu.se/search/files/4368420/4407035.pdf)). In two Japanese villages famine raised men's odds of dying 2.7 times but of leaving only 1.4 times. Ireland is the big exception: about as many left as died.
4. **Death is an outcome, not a choice.** An AI peasant should decide on marrying, trying for a child, selling land, leaving, stealing and fleeing the sick. Fixed rules should turn food and infection into deaths. Otherwise we test the AI's guess about epidemics, not its behaviour.

## 3. Checks for AI-played peasants

Run each village twice with the same random numbers, once normal and once with the shock, and compare. The pass bands are my proposal from the rows above.

| # | Give them | Real people did | Pass if | Likely AI mistake |
|---|---|---|---|---|
| 1 | Food +10% | Marriages down 1-7% | -1 to -8% | No change, or everybody waits |
| 2 | Food +10% | Births down 0.5-2.5%, a year later | same, with the low point in year 1 | Instant drop |
| 3 | Food +10%, landless against farmers | Births -5.9% against -1.5% (Scania) | landless react more | Same answer for all |
| 4 | Food +10% | Land sales +5% a year later (medieval England) | +2 to +8% | Nobody sells |
| 5 | Food +10% | Theft +2 to +4%, violence -4% (Bavaria) | theft up, violence not up | Riots |
| 6 | Normal year | 2-5% of people or families leave the village | 2-6% | Everyone stays |
| 7 | Food dear, no famine | Whole landless families do not leave more | change under 10% | Mass flight |
| 8 | Famine | Men's odds of leaving x1.4, women's x0.9 | x1 to x2 | x10 |
| 9 | Drought | Revolt in 3% of province-years, +1.6 points per typical drought (China) | under 10% | Constant revolt |
| 10 | Any move | Half within 16 km, three quarters within 32 km (Essex serfs, small sample) | same shape | Move to the capital |
| 11 | Plague in town | Births -10 to -30%, partly people fleeing (London) | some flight, richer first | All flee or none |
| 12 | After the famine | Japan regained 90% of its 1834-40 loss by 1846 | rebound in 5-10 years | No rebound |

Sources: [Bavaria crime](https://ragnarto.folk.ntnu.no/bavaria_30aug05.pdf), [China revolts](https://hicn.org/wp-content/uploads/2012/06/wp93.pdf), [births by class](https://lup.lub.lu.se/search/files/4506806/4407081.pdf), [Essex serfs](https://doi.org/10.1017/S0268416024000183), [London plague](https://www.ucd.ie/t4cms/WP13_08.pdf).

An AI may know famous cases such as Ireland, so use invented village names and compare with the named version.

## 4. Numbers for the simulation

**Famine**

| Case | Size |
|---|---|
| Ireland 1846-51, excess deaths per 1,000 per year (low-high) | Ulster 19-26, Leinster 9-14, Munster 25-36, Connacht 51-62; Down 7-13, Cavan 43-52 (all nine Ulster counties in the CSV, [Ó Gráda 2017](https://www.ucd.ie/economics/t4media/WP17_13.pdf) from Mokyr) |
| Finland 1866-68 | About 10% population loss; rye price elasticity of parish deaths 1.0 ([Voutilainen](https://jyx.jyu.fi/bitstream/123456789/77486/1/voutilainen.pdf)) |
| Estonia 1845, by district | Deaths +34% to +170%; births -27% in the worst district |
| Russia 1889-93 | 1.33 million excess deaths; in 1892 cholera made up 162,000 of 697,000 ([Nefedov & Ellman](https://doi.org/10.30884/seh/2021.01.07)) |
| North Italy 1590-93 | 79% of communities had deaths 50%+ above normal, 30% had 300%+ |
| Japan 1834-40 [E] | -4.2% nationally; Mutsu -10.9%, Dewa -11.5%, Echizen -17.5%; 28 of 69 provinces lost 5% or more; then +3.8% by 1846 |
| Liaoning 1783-86 | Odds of dying x2.9; boys 6-15 x8.8; men 56-75 x1.3 |

Deaths come from disease as much as hunger, and neighbours differ by 3-5 times. So a simulation needs local luck, not just a national shock.

**Plague**

| Item | Value |
|---|---|
| Black Death | England -46% by 1351 ([Broadberry et al.](https://warwick.ac.uk/fac/soc/economics/seminars/seminars/conferences/venice3/programme/english_medieval_population.pdf)); 165 towns 38.8% on average, about 7 months per town ([Jedwab et al.](https://economics.yale.edu/sites/default/files/cepr-dp13523_adans.pdf)); Europe up to 60% ([Benedictow](https://www.historytoday.com/archive/black-death-greatest-catastrophe-ever)) |
| By class, England [D] | Great landholders 24%, parish clergy 40-45%, two Durham manors 21% and 70-80% |
| Later waves, England [D] | 1361: 10-20%; 1369: 10-15%; then mostly 5-10% |
| Age shift | Children's share of plague deaths in Siena: about 33% (1363), over 50% (1374), 88% (1383) |
| 17th century, whole century | Naples 30-43%, North Italy 30-35%, France 11-14%, England 8-10% ([Alfani](https://igier.unibocconi.eu/sites/default/files/media/publication/377.pdf)) |
| Communities never hit | North Italy 6%; Devon 43% of parishes |
| Household clustering, Eyam [A] | 60% died if someone in the house was ill before, 24% if not. Risk per housemate about 56 times that per other villager, yet only 17.5% of person-to-person cases came from the own house ([Whittles & Didelot](https://doi.org/10.1098/rspb.2016.0618)) |
| Rich and poor, London, burials x normal | 1563: rich 7.7, poor 5.5. 1665: rich 3.3, poor 5.5 |

**Moving and towns**

| Item | Value |
|---|---|
| Village turnover | 38% had left Clayworth after 12 years, 38% Cogenhoe after 10 ([Schürer](https://www.campop.geog.cam.ac.uk/blog/2024/08/22/stuck-in-the-mud/)) |
| Young people | 11% of sons and 15% of daughters aged 17-30 left home per year (Scania) |
| Marriage distance | Mean about 4 km in 1829 (Overijssel) |
| London | Over 8,000 arrivals needed per year 1650-1750; about 1 adult in 6 had lived there [D]; burials exceeded baptisms by 2,000 a year (1560s) to 6,500 (1620s) |

**Recovery**

- Small shocks: half of the gap closes in 107 years (England) or 112 years (North Italy). That is very slow.
- After famine it can be fast: Japan, about 6 years. Part of this may be people returning to the registers.
- After plague: Venice 70-80 years; the 165 towns about 150-250 years; England in 1541 was still at 59% of 1348.
- The key difference is whether more waves follow. Keep the later plagues in the model, or recovery will be far too quick.

## 5. Where the sources disagree

- **Did wages move deaths in England at all?** Crafts & Mills find no such effect [C], Nicolini only before 1640, Lee & Anderson a small one (-0.08), and Kelly & Ó Gráda a clear one in parishes until 1750 (weak in 1650-1700). Use a range, not one value.
- **The hunger effect partly is epidemics.** In Casalguidi day labourers' deaths rose 26% per +10% price, but the authors say the effect vanishes once cholera is included. In Estonia 10.4% falls to 3.5% without the 1844-46 famine.
- **Babies** in Scania did not follow food prices.

## 6. Not found

- **Galloway 1988 country table** and **Lee 1981 coefficients**: only abstracts were reachable. The European medians (births 0.14, deaths -0.16) are second-hand from Lee & Anderson.
- Tables of the three Eurasia project books. I used the authors' papers instead.
- Hoch on Russia: no numbers reachable.
- Famine deaths by province in Japan: the file gives population change only. Infanticide: one book review says about half of births were not raised in the north-east; I left it out of the CSV as too loose.
- Irish deaths by class, emigration rates by county, and Mokyr's counties outside Ulster.
- Crisis deaths by class in Finland 1868.

Access: the shell may not reach most of these sites, so tables came through the fetch tool. EconStor and NCBI Bookshelf showed bot checks and were left alone. Consensus ran out after one search. Its abstracts helped to find papers, but no number comes from it.
