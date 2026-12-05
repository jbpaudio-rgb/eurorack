# Ajoute les codes LCSC connus dans une BOM JLCPCB ocTavio et fusionne les lignes en double.
# usage : python3 bom_lcsc.py entree.csv sortie.csv
import csv, sys
LCSC = {
    # condensateurs
    "10u 25V X5R/X7R 1206": "C13585", "10n C0G 10 nF C0G/NP0 1206": "C2991908",
    "220p": "C1603", "1n": "C1588", "47p": "C1671", "100n": "C14663", "100p": "C14858",
    # semi-conducteurs
    "SS14": "C2480", "1N4148W": "C81598", "BC847DS,115": "C549489", "MMBFJ112": "C258195", "TL074CDR": "C12594",
    # résistances 1 % 0603 de base (UNI-ROYAL 0603WAF..., pièces Basic JLCPCB)
    "10k 1% 0603": "C25804", "680 1% 0603": "C23228", "1k 1% 0603": "C21190", "22k 1% 0603": "C31850",
    "20k 1% 0603": "C4184", "47k 1% 0603": "C25819", "12k 1% 0603": "C22790", "100k 1% 0603": "C25803",
    "2k 1% 0603": "C22975", "1M 1% 0603": "C22935", "7k5 1% 0603": "C23234", "1k2 1% 0603": "C22765", "100 1% 0603": "C22775",
    # précision 0,1 % (couche mince) : pièces trouvées par JLC
    "1k 0.1% 0603": "C54973933", "100k 0.1% 0603": "C844888", "4k99 0.1% 0603": "C844461",
    "4k99 1% 0603": "C23046", "7k15 1% 0603": "C177873", "562 1% 0603": "C4165755",
    # trimmers Bourns 3314J
    "500 Bourns 3314J-1-501E": "C123873", "1k Bourns 3314J-1-102E": "C124640",
}
rows = list(csv.DictReader(open(sys.argv[1], newline="")))
out, seen = [], {}
for r in rows:
    k = (r["Comment"].strip(), r["Footprint"])
    if k in seen:
        seen[k]["Designator"] += "," + r["Designator"]; continue
    r = dict(r); r["Comment"] = r["Comment"].strip()
    if not r["LCSC Part #"] and r["Comment"] in LCSC:
        r["LCSC Part #"] = LCSC[r["Comment"]]
        r["Notes"] = r["Notes"].replace("laisser JLC choisir (Basic de preference)", "code LCSC fixe")
    import re
    m = re.match(r"^(\d+) (1%|0\.1%) 0603$", r["Comment"])          # "562 1% 0603" -> "562R 1% 0603" (JLC lisait 5621% = 5,6k)
    if m: r["Comment"] = f"{m.group(1)}R {m.group(2)} 0603"
    seen[k] = r; out.append(r)
w = csv.DictWriter(open(sys.argv[2], "w", newline=""), fieldnames=list(rows[0].keys()))
w.writeheader(); w.writerows(out)
print(len(rows), "lignes ->", len(out), "|", sum(1 for r in out if r["LCSC Part #"]), "avec code LCSC")
for r in out:
    if not r["LCSC Part #"]: print("  sans code :", r["Comment"])
