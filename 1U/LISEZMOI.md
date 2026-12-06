# ocTavio 1U (format Intellijel)

Façades 1U dans le style ocTavio : circuit imprimé noir, lettrage blanc, cadres façon Moog, logo ocTavio en bas. Sans bandes argent sur les côtés (`BANDES = False` dans `outils/gen1u.py`).

| Dossier | Façade | HP |
|---|---|---|
| USB | Prise USB (découpe USB-A + 2 vis) | 4 |
| SCOPE | Oscilloscope 2 canaux : CH 1 / CH 2, THRU, fenêtre d'écran, encodeur | 16 |
| NOISE1U | NOISE TOOLS : PULSE RATE, CLOCK / RANDOM, PULSE, PINK, WHITE, TRIG, IN, SAMPLE / TRACK, HOLD, IN, SLEW, SLEW TIME | 22 |
| VCA1U | DUAL VCA : IN A/B, CV A/B, VCA A/B (deux exemplaires dans la rangée) | 8 |
| FX1U | STEREO FX : TAP, CLK, PRE-DELAY, TONE, REV / DLY / CHO, DECAY, MIX, IN L/R, OUT L/R | 24 |
| MULT1U | MULT : IN A → 4 sorties, IN B → 4 sorties | 14 |
| OUT1U | OUTPUT : L, R, 2 LED, niveau L + R | 8 |
| ATT1U | ATT / INV : 4 boutons + inverseurs UNI / −/+, entrées A–D, sorties chaînées | 28 |

Rangée complète : `apercu-rangee-1U.png` (104 HP, sans ATT / INV).

## Format
- Hauteur 39,65 mm (norme Intellijel 1U, vérifiée)
- Largeurs du tableau Doepfer A-100 : 4 HP 20,0 / 8 HP 40,3 / 14 HP 70,8 / 16 HP 80,9 / 22 HP 111,4 / 28 HP 141,9 mm (24 HP : 121,58 mm)
- Fixation : centres à 7,5 mm du bord gauche, à 3,0 mm du haut et du bas (33,65 mm entre les rangées), 2e colonne à un multiple de 5,08 mm ; fentes 5,2 × 3,2 mm (compatibles avec les trous ronds Ø 3,2 mm d'Intellijel)
- Perçages (mêmes que les modules 3U ocTavio) : jack 6,2 mm, pot 7,5 mm, inverseur en « double-D » Ø 5,4 mm avec méplats à 4,3 mm (relevé sur une façade Quadratt), LED 3,2 mm, bouton TAP 5,4 mm, encodeur 7,2 mm
- Textes : titre 2,4 mm (comme les modules 3U), étiquettes 1,3 mm, petites étiquettes 1,1 mm (plus petits qu'en 3U, faute de place) ; logo 10 mm de large

## ⚠ Avant fabrication
Les positions ont été relevées sur des captures d'écran (précision ±0,3 mm). Mesurer au pied à coulisse sur les vrais modules (centre des jacks, pots, inverseurs, LED, écran, USB, vis) et corriger `outils/modules1u.py`, ainsi que les diamètres des perçages.

## Gabarits papier
`gabarits-1U-1-1.pdf` : chaque façade à l'échelle 1:1 (format Letter). Imprimer à 100 %, vérifier la ligne de 100 mm, découper le contour, percer les trous (croix = centres) et poser sur le vrai module.

## Régénérer
`python3 outils/gen1u.py` (positions dans `outils/modules1u.py`).
