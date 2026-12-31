# Licences of the data, texts and pictures

The [MIT licence](LICENSE) covers the code only (`.py`, `.sh`, `.c`), not the old counts written inside it. Everything else has the licence of its sources:

| What | Licence | Because |
|---|---|---|
| `data/` | one licence per file, see [data/datasets.csv](data/datasets.csv) | the tables come from different places. **`sweden_noncommercial.csv` (CC BY-NC-SA 4.0) and `ireland_houses_noncommercial.csv` (CC BY-NC-SA 1.0) may not be used commercially** |
| `data/hainaut.csv`, `data/holland.csv`, `data/brabant.csv`, `data/low_countries_places.csv`, `research/map_1470/` | CC BY-SA 4.0 | made from (Re)counting the Uncounted and the Historical Atlas of the Low Countries, Stapel and others |
| `data/japan.csv`, and the Japanese rows in `research/atlas/` | CC BY-SA 4.0 | after tables in Japanese Wikipedia |
| `open_map/` | CC BY-SA 4.0 | made only from counts that may be passed on; the licence of every source stands in [open_map/sources.csv](open_map/sources.csv). `towns.csv` and the places of today in `how_it_was_made/naples_towns.csv` and `france_parishes.csv` are from GeoNames, CC BY 4.0 |
| the files in HYDE's format (not in this repository, made by `tools/build_hyde_format.py`) | our cells CC BY-SA 4.0, all other cells CC BY 3.0 | the cells in Europe, Japan, Korea and Mongolia are the open map, spread over the land with the help of HYDE 3.5. All others are HYDE 3.5, Klein Goldewijk and others, unchanged. `source.asc` in `cells.zip` says which is which |
| the viewer (one `.html` file, not in this repository, made by `tools/build_viewer.py`) | CC BY-SA 4.0 | it holds the open map, its HYDE column and its list of towns (GeoNames, CC BY 4.0). All of them, and the source and licence of every count, are named in the file. Land and sea: next line |
| `tools/viewer_land.csv.gz` | CC BY 3.0 | land, and the land of China and Taiwan, from two grids of HYDE 3.5 (`maxln_cr` and `iso_cr`), Klein Goldewijk and others. No borders of old prefectures |
| `research/hyde_format/`: tables and picture | CC BY-SA 4.0 | made from the open map and HYDE 3.5. `low_countries_1470.csv` also from (Re)counting the Uncounted and the Historical Atlas of the Low Countries, Stapel and others |
| `research/timespan/counts/` | CC BY-SA 4.0 | old counts from 1845 to 1974, in `eastern_1900/` from 1854 to 1907, and in `hanze/` and `censuses/` from 1850 to 2022, most of them HANZE 2, Paprotny and Mengel 2023, CC BY 4.0. `compared.csv` also has totals of the United Nations, World Population Prospects 2024, CC BY 3.0 IGO, and the parts in `cuts.csv` come from provinces of geoBoundaries (CC BY 4.0: Croatia, World Bank Group; Lithuania, State Enterprise Centre of Registers; Hungary, Lechner Knowledge Center. CC BY 3.0: Sweden, Erik Frohne. Bulgaria public domain) and HYDE 3.2.1 (CC BY 3.0). `portugal.csv` is made from municipalities of geoBoundaries (CC BY 4.0, Direção-Geral do Território), a list of Eurostat and HYDE 3.2.1. The British numbers of 1951, 2001 and 2020 contain data of the Office for National Statistics (Open Government Licence v3.0) and Parliamentary information (Open Parliament Licence v3.0), and are divided with its Index of Place Names, which contains OS data © Crown copyright and database right 2024, and with data provided by the [Historic County Borders Project](https://county-borders.co.uk). The licence of every source stands in its [sources.csv](research/timespan/counts/sources.csv). The counts before 1870 in `before_1870/` are from books that are free by age, from the Spanish statistics office (INE, www.ine.es, CC BY 4.0), Insee (Licence Ouverte 2.0), the Croatian Bureau of Statistics (Državni zavod za statistiku, which forbids copying only without its full name as the source) and the Statistical Office of the Republic of Slovenia (free if it is named), and are divided with GeoNames (CC BY 4.0), HYDE 3.5 (CC BY 3.0) and Sablin and others 2015 (CC BY 4.0). Those near 1900 in `eastern_1900/` are from books that are free by age, among them the Serbian census of 1900, whose [terms](https://www.stat.gov.rs/en-us/copyright/) ask us to name the Statistical Office of the Republic of Serbia (hidden-census changed its numbers from its districts to the regions of today, not the office), and are divided with the same three, with Natural Earth (public domain), with the areas of the old counties of Hungary in the countries of today from the English Wikipedia (CC BY-SA 4.0) and with the villages of the Romanian census of 1930, one of the three books named next. Three books have no licence (one says only © 1975), and jaksy9 decided on 31 December 2026 to use their numbers. The borders of the districts of 1897 are after a drawing by Altes, CC BY-SA 4.0 (after one by Hellerick), and the governorates of Sablin and others 2015, CC BY 4.0, their division after HYDE 3.5, CC BY 3.0, and the places after GeoNames, CC BY 4.0 |
| `baselines/`, `results/hyde.csv` | CC BY 4.0 | sums of HYDE 3.5, Klein Goldewijk and others, CC BY 3.0 |
| `research/china/` | CC BY-SA 4.0 | read from old books in Chinese Wikisource. Names, numbers and areas of the prefectures follow Zheng and Wu 2026, see below |
| `research/atlas/`: tables, and the old counts inside the code | CC BY-SA 4.0 | made from HYDE, from tables in Wikipedia and from old books |
| `research/atlas/atlas_regions_ireland_noncommercial.csv` | CC BY-NC-SA 1.0, **not for commercial use** | rests on the houses by county of Dickson, Ó Gráda and Daultrey 1982 |
| `research/atlas/atlas_maps.png`, `atlas_countries.csv`, `research/england/*.png` | free to show with the name of this project, not for commercial use | they also use Swedish and Irish numbers with a non-commercial licence, or English numbers whose source states no terms |
| `README.md` files, `docs/`, `research/notes/`, all other result tables | CC BY 4.0 | our own texts and scores |

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

## What is left out
These numbers are not in this repository, because their source forbids passing them on or says nothing about it:

- England by county, 1086 to 1801 (Broadberry, Campbell and van Leeuwen 2010; Wrigley 2007), and the villages of the poll tax of 1377 (Victoria County History)
- China by province, 1776 to 1851 (Cao Shuji, printed by Ni Yuping), and the borders of old prefectures (Zheng and Wu 2026, CHGIS)
- Italy by province (Mariella, Postigliola and Rota 2020), the Netherlands (Paping 2014), Spain in 1705 and 1752 (Pérez García), Hungary in 1495 (Kubinyi 1996)
- the Italian states from 1550 to 1790 (Felloni, after Beloch), and Sweden by county in 1571, 1620 and 1699 (Palm)
- Danish parishes in 1787, and the parish births and deaths of Finland (finpop)

The [open map](open_map/README.md) replaces them with free counts, mostly from old books.

On 28 December 2026 a program compared every version of every file in this repository with these tables and found none of them. The villages of 1377 were checked by reading the files.

## One open point: China
[Zheng and Wu 2026](https://doi.org/10.6084/m9.figshare.30518417) state no licence for their data. Their files are not here. But our tables in `research/china/` use their list of prefectures (names and ID numbers), `research/atlas/` uses the names, and we added up land and HYDE inside their borders. The code of the full map takes the counts of 1102 and 1820 from their table. The counts themselves are from old books: 533 of the 554 values also stand in our own reading of these books, the other 21 are only in theirs. The open map uses only our own reading. If you are one of the authors and object, please open an issue.

This page is not legal advice.
