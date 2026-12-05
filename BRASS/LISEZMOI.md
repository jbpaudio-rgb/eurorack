# Octavio BRASS — fuzz octave + filtre cuivre, Eurorack 8 HP (rev 0.1)

D'après le Maestro Brass Master des années 70 (relevé de General Guitar Gadgets, 2009). Le circuit de la pédale est gardé tel quel : transistors discrets sur un rail de 9 V, anneau de diodes + transfo pour l'octave au-dessus, filtre double-T autour d'un Darlington pour le timbre « cuivre ». Le PDF de GGG n'est pas dans le dépôt : ils interdisent de le reposter ailleurs que sur leur site.

## Façade
- **INPUT** : niveau d'entrée. Un diviseur fixe (÷19) ramène un signal Eurorack de 10 Vpp au niveau d'une guitare (~0,5 Vpp) ; INPUT dose à partir de là.
- **DRIVE** : attaque du fuzz (le bouton Sensitivity, VR1 de la pédale ; renommé pour tenir en 8 HP).
- **VOLUME BASS** : le son direct (VR2), **VOLUME BRASS** : le son traité (VR3). Les deux se mélangent dans la sortie.
- **HARMONICS HIGH / LOW** (Sw2) : HIGH ajoute l'octave brute, avant le filtre, au son BRASS.
- **BRASS 2 / 1** (Sw3) : deux réglages du filtre. BRASS 1 = formant aigu (~5 kHz : 3k3 / 6k8 / 6k8), BRASS 2 = formant grave (~720 Hz : 22k / 47k / 47k).
- **Jacks en bas** : **IN**, **OUT**.

## Ce qui change par rapport à la pédale
| Pédale | Module |
|---|---|
| Pile / bloc 9 V, D5, C16 | LM317 réglé à 9,06 V depuis le +12 V (le 8 V de l'étage de sortie reste : 820 Ω + 10 µF) |
| Interrupteur au pied 3PDT + LED | supprimés (pas de bypass en Eurorack) |
| Sw3 (3PDT Brass1/Brass2) | CD4053 (3 inverseurs analogiques) commandé par un inverseur SPDT à levier |
| 2N3391 | BC850C (CMS, gain encore plus élevé) |
| 2N5308 | MMBTA14 (Darlington CMS) |
| 1N914 | 1N4148W |
| Électrolytiques 1 µF | céramiques X7R ; 4n7, 10n et 47n du filtre en C0G |
| Sortie directe (~niveau guitare) | tampon TL074 avec **RV5 OUT GAIN** (×1 à ×3) |

## Réglage
- **RV5 OUT GAIN** : un oscillateur dans IN, INPUT à fond, BASS et BRASS à fond → tourner pour ~10 Vpp à la sortie.

## Circuit
- Q1 préampli (le son BASS sort de son émetteur), Q4 ampli de fuzz après SENSITIVITY, Q5 déphaseur collecteur / émetteur vers l'anneau de diodes et le primaire à point milieu du transfo : redressement double alternance = octave au-dessus.
- Q6 tampon, puis filtre double-T (C13 / C14 / shunt R, R / R / shunt C12) en contre-réaction autour de Q7.
- Q2 / Q3 : étage de sortie d'origine, sur 8 V.
- 1 × LM317, 1 × CD4053, 1 × TL074 (tampon de sortie), 7 transistors, 89 composants.

## À vérifier avant de commander
- Carte placée, **pas encore routée**.
- **T1 Xicon 42TM018-RC** : pas monté chez JLCPCB, à acheter chez Mouser et à souder soi-même (6 fils souples). Empreinte : 2 rangées de 3 trous à 6,35 mm, rangées à 20 mm : à mesurer sur la pièce reçue avant de commander la carte.
- Hauteur de T1 au dos : ~17 mm.
- Le circuit n'a pas encore été simulé ni monté : le gain de sortie et le diviseur d'entrée sont à confirmer sur le premier prototype.
