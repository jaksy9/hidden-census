# Notes to russia_1858.csv

- **Title:** Статистическія таблицы Россійской имперіи, издаваемыя, по распоряженію Министра Внутреннихъ Дѣлъ, Центральнымъ Статистическимъ Комитетомъ. Выпускъ второй. Наличное населеніе имперіи за 1858 годъ.
- **Editor:** А. Бушенъ (title page). **Place, year:** Санктпетербургъ 1863.
- **Link:** https://archive.org/details/statisticheskietablitsyrossijskojimperii3
- **Rights:** book of 1863, free by age (as the task says). No licence of the scan was looked up.
- **Counted:** "наличное населеніе", the people present, men and women, for 1858.
- **Area:** square versts, "безъ внутренн. водъ" (without inland waters). The columns for square miles and density were not copied.
- **Pages:** PDF 176-192 = printed 158-174 (European Russia), PDF 194 = 176 (Ставропольская губ., Черноморскаго Каз. Войска Земля), PDF 197 = 179 (Тобольская губернія). PDF 193, 195, 196 and 198 hold other provinces only.
- **How:** read from pictures, every number twice (the second time against larger cuts, from the last page to the first). The text layer was not copied from.
- A two-line name is written as one word. Abbreviations stay as printed ("Александровск.", "Лодейнопольск."). Governorate names are capitals in the print, here in normal letters.

## Footnotes that change what a number means

- **p. 158 (PDF 176), Астраханская губ.:** "Сверхъ постояннаго населенія въ Астраханской губерніи кочуютъ Калмыки (40,814 м. п. 38,509 ж. пола, всего 79,323 д.) и Киргизы Внутренней Орды (66,897 м. 66,898 ж. п. всего 133,795 д.). Съ причисленіемъ этихъ народовъ приходится вообще въ губерніи, на 192 899,2 кв. в. [...] 242,305 м. п. 235,187 ж. п. 477,492 об. п."
  English: besides the settled people, Kalmyks (79,323) and Kirghiz of the Inner Horde (133,795) roam in the governorate. With them it has 477,492 people. **The uezds and the TOTAL line (264,374) are without them.**
- **p. 171 (PDF 189), Таврическая губ.:** Симферопольскій "Съ Севастопольскимъ военнымъ губернаторствомъ" (with the Sevastopol military governorate). Ѳеодосійскій "Съ Керченскимъ градоначальствомъ" (with the Kerch town governorate).
- **p. 173 (PDF 191), Херсонская губернія:** Херсонскій "Съ Николаевскимъ военнымъ губернаторствомъ" (with the Nikolaev military governorate). Одесскій "Съ Одесскимъ градоначальствомъ" (with the Odessa town governorate).
- **p. 176 (PDF 194), Ставропольская губ.:** the numbers include the former Caucasus Line Host ("бывшаго Кавказскаго линейнаго войска, нынѣ Кубанскаго и Терскаго"): Ставропольскій 59,434 men + 59,317 women = 118,751; Кизлярскій, with the Kalmyks of the Mozdok regiment, 23,860 + 23,996 = 47,856; Пятигорскій 29,060 + 27,644 = 56,704; together 112,354 + 110,957 = 223,311. In 1860 the whole host had 164,399 men + 153,757 women = 318,156. So 52,045 men + 42,800 women = 94,845 of the host lived outside the governorate.
- **p. 177 (PDF 195), not in the CSV:** "Сверхъ того внѣ предѣловъ Ставропольской губернія въ Владикавказскомъ округѣ, за Кубаномъ, въ Кабардѣ, Чечнѣ, Дагестанѣ и присулакскихъ аулахъ": Кавказскаго Линейнаго войска 52,045 men, 42,800 women, 94,845 people; "Горцевъ примѣрно" (mountain people, roughly) 400,000 + 400,000 = 800,000. One area for both, 89,954.5 square versts. This covers land beyond the Kuban, but the print does not divide it.
- **p. 179 (PDF 197), Тобольская губернія:** "Съ включеніемъ Сибирскаго казачьяго Войска (4. 5. 6 полки 18056 м. п., 18809 ж. п., 36865 об. пола) расположеннаго въ разныхъ округахъ." English: the TOTAL includes regiments 4, 5 and 6 of the Siberian Cossack Host, who live in several okrugs. The lines of the 9 okrugs are smaller than the TOTAL by exactly these numbers, **so the okrug lines are without them.**

## Where the print does not add up

Nothing was corrected. "Row" = printed people minus (men + women). "Column" = printed TOTAL minus the sum of the lines. The last column is arithmetic only: the cell where both misses meet.

| Page | Governorate | Unit | Row | Column | Cell where both meet |
|---|---|---|---|---|---|
| 158 | Архангельская | none, every row adds up | 0 | men +100, people +100 | cannot be told |
| 158 | Астраханская | Красноярскій | -10 | people +10 | people 26929 |
| 158 | Бессарабская | Сорокскій | +600 | men +661, women -61 | men 56548 and women 53153 |
| 159 | Владимірская | Юрьевскій | -1000 | people +1000 | people 82921 |
| 160 | Вологодская | Грязовецкій | -9000 | men -9000 | men 49478 |
| 161 | Вятская | Сарапульскій | -30 | women -30 | women 125552 |
| 162 | Казанская | Цывильскій | -10 | people +10 | people 109509 |
| 163 | Кіевская | Каневскій | +10 | people -10 | people 157148 |
| 164 | Курская | Фатежскій | -63 | women -63 | women 53970 |
| 165 | Минская | Борисовскій | -1000 | men -1000 | men 52986 |
| 167 | Орловская | Брянскій | +1000 | people -1000 | people 99059 |
| 167-168 | Пензенская | Мокшанскій | +7 | women +7 | women 49242 |
| 171 | Смоленская | Бѣльскій | -100 | women -100 | women 60119 |
| 173 | Харьковская | Изюмскій | -1000 | women -1000 | women 86345 |
| 173 | Харьковская | Старобѣльскій | -180 | people +180 | people 260081 |
| 179 | Тобольская | none, every row adds up | 0 | men +18056, women +18809, people +36865 | the Cossacks of the footnote |

Areas, printed TOTAL minus the sum of the lines: Виленская +0.5, Гродненская -50, Екатеринославская -300, Могилевская +0.21, Московская +0.3, Оренбургская +630.1, Подольская -10, Тверская -10, Тобольская +1000.

Екатеринославская: the TOTAL line says "въ 7 уѣздахъ", but 8 are listed and all 8 are in the sum.

"Всего" of European Russia (p. 174): 29,367,422 men, 29,963,330 women, 59,330,752 people. The 49 TOTAL lines give 29,259,711 + 29,857,923 = 59,117,634. The difference is exactly the nomads of the Astrakhan footnote (107,711 + 105,407 = 213,118). Area: printed 4,175,286.1, the 49 TOTAL lines give 4,173,287.39 (+1,998.71).

## General table, printed pages 182-185 (PDF 200-203), columns "въ губерніи вообще"

Copied to general_table_1858.csv, only the 52 governorates used here. 49 of 52 are the same as the TOTAL lines. Its 49 rows for European Russia add up to its printed total in all three columns.

| Governorate | Uezd table | General table | What it is |
|---|---|---|---|
| Астраханская | 134594 / 129780 / 264374 | 242305 / 235187 / 477492 | general table with the nomads |
| Тамбовская, men | 953594 | 593594 | general table does not add up with its own women and people (360000 too low) |
| Тульская, men | 593703 | 953703 | general table does not add up with its own women and people (360000 too high) |

For Тамбовская and Тульская the general table's own columns for towns and uezds (p. 182) add up to the numbers of the uezd table: 71436 + 882158 = 953594, and 56023 + 537680 = 593703.
The general table spells "Ставрапольская".
