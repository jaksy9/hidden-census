"""Which part of a region of today lay in which old province of the Kingdom of Naples: worked out from the hearths of 1561, town by town.

    python open_map/how_it_was_made/naples_parts.py     prints the parts, as they stand in older_counts.py (NAPLES), in data_open.py (IT1800) and in research/atlas/data_new.py (IT1561)

naples_towns.csv holds the towns of Mazzella 1601 (pages 35 to 317), read twice from the page pictures, each with its commune or village of today and the province of today after GeoNames.
"found in Giustiniani": the name alone did not say which town it is, but his dictionary of 1797 to 1805 has a town with the same hearths of 1561 in the same province. An empty province: not found, 1.1 % of the hearths, left out here.
Villages that Mazzella lists a second time, below their town, are not in the table. Nor are four entries without a number, the total of Olevano beside its four parts, and San Giorgio in Calabria Ultra, which has the same 1,056 as Polistena in the line of "Polistena di S. Giorgio".
Page 88, with a part of Principato Citra, is missing in the scan. Three of its towns lie outside today's province of Salerno and are here after Giustiniani; the others change no part.
A part is hearths in the old province / hearths of the whole region of today. The same parts stand for all counts from 1505 to 1788. That is an assumption: the towns did not all grow alike.
"""
import csv
from collections import defaultdict
from pathlib import Path

# Not in the lists of hearths, because it was the Pope's: the parts of Frosinone, Latina and Rieti, set by hand as in the count of 1800, and the town of Benevento.
# Rieti: 55,563 people belonged to the district of Cittaducale and 77,976 to that of Rieti in 1861 (legal population, pages 166 and 168 of https://ebiblio.istat.it/digibib/Censimenti%20popolazione/censpop1861/IST7875_statisticaitalia.pdf), .42 for Naples; of the people present it was .38. So .4 stays.
# Benevento: 20,184 people in the town and its villages in 1816 (Hassel 1824, page 197), beside the hearths of the rest with the people per hearth of their old province in 1793 (pages 184 to 186)
BENEVENTO = sum(h * people / hearths for h, people, hearths in ((2801, 584804, 58152), (7772, 362361, 30535), (950, 209675, 15693), (2012, 251828, 20804)))
IN_THE_KINGDOM = {"Benevento": round(BENEVENTO / (BENEVENTO + 20184), 2), "Frosinone": .4, "Latina": .35, "Rieti": .4}
# Naples and its villages paid no hearth tax. The part of the province of Napoli that lay in Principato Citra (Castellammare, Gragnano, Capri and others) comes from people instead:
# 2,321 hearths, and in 1788 the province had 485,899 people on 47,562 hearths of 1561; beside 723,296 / .85 people in today's province of Napoli in 1793 (Hassel 1824, page 184)
NAPOLI = 2321 * 485899 / 47562 / (723296 / .85)
SMALLEST = .02   # a smaller part is left out


def towns() -> list[dict]:
    return list(csv.DictReader(open(Path(__file__).with_name("naples_towns.csv"), encoding="utf-8")))


def parts() -> dict[str, dict[str, float]]:
    """old province -> region of today -> part, on the borders of 1561."""
    h = defaultdict(lambda: defaultdict(int))
    for r in towns():
        if r["province_today"]:
            h[r["province_today"]][r["old_province"]] += int(r["hearths"])
    out = defaultdict(dict)
    for region, by in h.items():
        whole = sum(by.values())
        share = {p: n / whole for p, n in by.items()} if region != "Napoli" else {"Principato Citra": NAPOLI, "Terra di Lavoro": 1 - NAPOLI}
        share = {p: s for p, s in share.items() if s >= SMALLEST}
        part = {p: round(s / sum(share.values()) * IN_THE_KINGDOM.get(region, 1), 2) for p, s in share.items()}
        part[max(part, key=part.get)] += round(IN_THE_KINGDOM.get(region, 1) - sum(part.values()), 2)
        for p, x in part.items():
            out[p][region] = round(x, 2)
    return dict(out)


def parts_1793() -> dict[str, dict[str, float]]:
    """The same for the count of 1793, which stands on the borders after 1806. What moved is taken from the districts and towns that Hassel 1824 names (pages 184 to 187), if nothing else is said."""
    p = {k: dict(v) for k, v in parts().items()}
    # the province of Naples is new, and has Castellammare and Capri. Hassel still names Gragnano under Principato Citra, but it lay in the new district of Castellammare (https://it.wikipedia.org/wiki/Distretto_di_Castellammare), so nothing is left there.
    # How today's province lay in Naples and in Terra di Lavoro is set by hand, as before
    p["Naples"] = {"Napoli": .85}
    p["Terra di Lavoro"]["Napoli"] = .15
    del p["Principato Citra"]["Napoli"]
    # Viggiano and Moliterno went from Basilicata to Principato Citra, Matera from Terra d'Otranto to Basilicata
    potenza = {k: sum(int(r["hearths"]) for r in towns() if r["province_today"] == "Potenza" and r["old_province"] == k) for k in ("Principato Citra", "Basilicata")}
    moved = sum(int(r["hearths"]) for r in towns() if r["old_province"] == "Basilicata" and r["town"] in ("Viggiano", "Moliterno"))
    p["Principato Citra"]["Potenza"] = round((potenza["Principato Citra"] + moved) / sum(potenza.values()), 2)
    p["Basilicata"]["Potenza"] = round(1 - p["Principato Citra"]["Potenza"], 2)
    p["Basilicata"]["Matera"] = 1
    del p["Terra d'Otranto"]["Matera"]
    # the Pope's town of Benevento is counted with Principato Ultra
    p["Principato Ultra and Benevento"] = p.pop("Principato Ultra")
    p["Principato Ultra and Benevento"]["Benevento"] = round(p["Principato Ultra and Benevento"]["Benevento"] + 1 - IN_THE_KINGDOM["Benevento"], 2)
    # Molise and Capitanata kept their old border until the decree of 4 May 1811 gave Larino and Termoli to Molise (Guida generale degli Archivi di Stato, Campobasso, page 788). Hassel still has Termoli in Capitanata,
    # and 102 places and 209,675 people in Molise. The deputies of the old Molise wrote of its "102 paesi" and 203,000 people in September 1806 (State Archive of Naples, printed at https://www.pontelandolfonews.com/storia/pontelandolfo-2/la-legge-che-distaccava-il-contado-di-molise-dalla-capitanata/)
    # Abruzzo Ultra was divided, and Sulmona came from Abruzzo Citra to L'Aquila, and Popoli with it (https://it.wikipedia.org/wiki/Distretto_di_Sulmona)
    ultra, citra = p.pop("Abruzzo Ultra"), p.pop("Abruzzo Citra")
    popoli = round(sum(int(r["hearths"]) for r in towns() if r["old_province"] == "Abruzzo Citra" and r["place_today"].startswith("Popoli")) / sum(int(r["hearths"]) for r in towns() if r["province_today"] == "Pescara"), 2)
    citra["Pescara"] = round(citra["Pescara"] - popoli, 2)
    p["L'Aquila"] = {"L'Aquila": 1, "Rieti": ultra["Rieti"], "Pescara": popoli}
    p["Teramo"] = {"Teramo": 1, "Pescara": ultra["Pescara"]}
    p["Chieti"] = {r: x for r, x in citra.items() if r != "L'Aquila"}
    # so was Calabria Ultra
    ultra = p.pop("Calabria Ultra")
    p["Reggio Calabria"] = {"Reggio Calabria": 1}
    p["Catanzaro"] = {r: x for r, x in ultra.items() if r != "Reggio Calabria"}
    return p


if __name__ == "__main__":
    for title, q in (("borders of 1561", parts()), ("count of 1793", parts_1793())):
        print(title)
        for province, p in q.items():
            print(f"  {province}: " + ", ".join(r + (f" {x:.2f}".replace("0.", ".") if x < 1 else "") for r, x in sorted(p.items(), key=lambda a: -a[1])))
