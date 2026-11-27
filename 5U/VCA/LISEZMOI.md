# ocTavio 902 VCA — 5U / MU format dotcom, à souder soi-même (rev 5U-0.1)

C'est le même circuit que le VCA Eurorack rev 0.7, avec les mêmes fonctions : CV LEVEL, RESPONSE LIN↔EXP, FIXED CONTROL VOLTAGE 0–6, 2 entrées, OUT + / OUT −, 3 entrées CV.
Il est adapté au format **MU / dotcom** (Synthesizers.com) :
- façade 1 MU = 2,125" × 8,75" (53,975 × 222,25 mm) ;
- alimentation **±15 V** par le connecteur dotcom 6 broches ;
- jacks **6,35 mm (1/4")** ;
- **toutes les pièces sont traversantes**.

![façade pliée](facade-tole/apercu-tole.png) ![façade](apercu-facade-5u.png) ![carte](apercu-carte-5u.png)

## Contenu
- `octavio-902-vca-5u.kicad_pcb` : la carte 48 × 122 mm, 2 couches, **placée et routée**. Toutes les liaisons sont faites et les écartements sont vérifiés (pistes 0,4 mm, isolement 0,3 mm). Il y a un plan de masse des deux côtés.
- `facade-tole/` : **la façade en tôle d'aluminium pliée, façon Moog / dotcom** (recommandée). Modèle 3D STEP + DXF de sérigraphie.
- `panel/` : variante plate en PCB aluminium 1,6 mm (vernis noir, sérigraphie blanche, bandes argent), sans plis.
- `FABRICATION/` : les Gerbers de la carte et de la façade, prêts à envoyer chez JLCPCB **sans assemblage**.
- `octavio-902-vca-5u-ACHATS.csv` : la liste d'achat complète.
- `octavio_5u.pretty` : les empreintes traversantes.
- `../../outils/5U/` : les scripts qui produisent tout ça (pièces, placement, routage Freerouting, façade).

## Ce qui change par rapport à l'Eurorack
| | Eurorack | 5U dotcom |
|---|---|---|
| Alimentation | ±12 V, nappe 10 broches | ±15 V, MTA-100 6 broches (1 = +15, 2 = détrompeur, 3 = +5 inutilisé, 4 = GND, 5 = −15, 6 = libre) |
| R1 (haut du FIXED CV) | 100k | **150k** : on garde 0–6 V |
| R15 (décalage du convertisseur expo) | 23k7 | **29k4** |
| R19 (courant de référence expo) | 47k | **59k** |
| R22 (polarisation de la paire, VB ≈ 4,8 V) | 15k | **21k5** |
| Paires de transistors | BC847DS (CMS) | **BC547C appariés à la main**, collés face plate contre face plate |
| Ampli-op | TL074/TL072 en SOIC | TL074CN / TL072CP en DIP sur supports |
| Jacks, pots | sur la carte | **sur la façade, reliés par fils**, comme les modules dotcom |

## Fabrication
- **Carte** (JLCPCB) : `octavio-902-vca-5u-CARTE-gerbers.zip`, FR4 2 couches 1,6 mm, HASL. Ne pas cocher l'assemblage.
- **Façade pliée** (JLCCNC, service *Sheet Metal*) : `octavio-902-vca-5u-FACADE-TOLE-JLCCNC.zip`.
  - Téléverser le **STEP** (le modèle 3D est obligatoire).
  - Matériau : **aluminium 5052, 1,5 mm** (0,062", comme les dotcom).
  - Finition : **anodisation noire** (ou peinture poudre noire) + **sérigraphie blanche**. Le **DXF** se dépose dans la section *Surface Treatment* : calque `SERIGRAPHIE_BLANC` pour la sérigraphie, calque `TROUS` pour les perçages.
  - Forme : façade 53,8 × 222,25 mm. Les deux côtés sont pliés à 90° vers l'arrière, sur 12,7 mm de profondeur (rayon intérieur 1,25 mm). Les plis s'arrêtent à 10,5 mm du haut et du bas pour que la façade reste à plat sur les rails 3/8". Il y a de petites encoches de dégagement au bout des plis.
  - Les côtés pliés seront noirs comme le reste. Pour avoir des bords argent comme sur certains Moog, il faut demander à JLCCNC de masquer les plis avant l'anodisation (note de commande, sans garantie).
- **Variante plate** (JLCPCB) : `octavio-902-vca-5u-FACADE-PCB-plate-gerbers.zip`. PCB **aluminium** 1,6 mm, vernis **noir**, sérigraphie **blanche**, **HASL sans plomb** (sinon les bandes argent seraient dorées).

## Montage (ordre conseillé : du plus bas au plus haut)
1. **Apparier les transistors.** Mesure le Vbe de chaque BC547C au multimètre en mode diode (base → émetteur), tous à la même température. Garde deux paires à **±1 mV** près : Q1/Q2 (paire A) et Q3/Q4 (paire B). Les autres servent pour Q5.
2. Les résistances : les valeurs sont écrites sur la carte, sans sens.
3. Les diodes : la bande va du côté de la pastille carrée. 1N4148 pour D3–D5, zeners 8V2 pour D6–D7, 1N5817 pour D1–D2.
4. Les supports DIP : l'encoche va du côté du « V » dessiné. Les condensateurs céramiques.
5. Les transistors : pour chaque paire, Q1 contre Q2 et Q3 contre Q4, les faces plates se touchent, comme le dessin. Mets une goutte de colle (ou une gaine thermo autour des deux) pour qu'ils restent à la même température.
6. Les trimmers RV1 et RV2, puis les électrolytiques : la patte longue (+) va dans la pastille carrée.
7. **J1** : arrache la broche 2 du connecteur 640456-6 avant de le souder. C'est le détrompeur dotcom.
8. Les circuits intégrés sur leurs supports, à la fin.

## Câblage façade → carte (fils 24 AWG d'environ 15 cm)
- **Jacks** (J2–J8) : la broche **T** va à la pointe du jack, la broche **G** au manchon.
  - **Entrées** (IN 1, IN 2, CV 1, CV 2, CV 3) : sur le jack lui-même, relie aussi la cosse de coupure au manchon. Comme ça, une entrée vide est à la masse, comme sur l'original.
  - Sorties (OUT +, OUT −) : la cosse de coupure n'est pas utilisée.
- **Pots** (J9–J11), vus de face, tige vers toi et cosses en bas : cosse gauche = **1**, curseur = **2**, cosse droite = **3**.
  - FIXED CV = 100k B
  - CV LEVEL = 10k B
  - RESPONSE = 10k B (1 = LIN, 3 = EXP)
- La carte (48 mm de large) passe entre les deux plis (51 mm à l'intérieur). Elle se fixe derrière la façade avec **4 entretoises M3 de 35 mm** (trous déjà percés dans la façade). Le côté soudure fait face à la façade.

## Réglages (une fois, comme sur l'Eurorack)
1. Rien de branché, FIXED CV à 0 : règle **RV2 (OFFSET)** pour avoir 0 V sur OUT +.
2. Un LFO lent dans CV 1, rien en entrée, CV LEVEL au max : règle **RV1 (CV REJECT)** pour qu'il n'y ait plus de « pompage » en sortie.

## À vérifier avant de commander
- **Fixation de la façade** : 4 fentes 6 × 3,6 mm à 4,76 mm des bords haut et bas (milieu des rails 3/8") et à 8 mm des côtés. Compare avec ton boîtier : les boîtiers dotcom en bois acceptent des vis à bois n'importe où sur le rail.
- **Canons des pots et des jacks** : les trous font 9,7 mm (3/8"). Si tes pots ont un canon M7, ajoute une rondelle.
- **Profondeur** : entretoises 35 mm + carte + composants ≈ 55 mm derrière la façade.
- La consommation est d'environ 15 mA par rail. Le +5 V n'est pas utilisé.
