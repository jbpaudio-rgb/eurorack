# ocTavio STEREO REVERB — réverbe stéréo, 20 HP (rev 0.1)

La réverbe du Mutable Instruments Beads, sortie du module et enrichie. Même topologie (Griesinger / Dattorro : 4 passe-tout de diffusion, puis une boucle de 2 × (2 passe-tout + 1 délai)), avec beaucoup plus de réglages.

Le code de Beads est sous licence MIT (Emilie Gillet, github.com/pichenettes/eurorack). La mention de licence est conservée dans `stereo_reverb.h`. Le nom « Mutable Instruments » et le nom « Beads » ne figurent pas sur le module.

![façade](apercu-facade-stereoreverb.png)

## Commandes

| Bouton | Effet |
|---|---|
| SIZE | Longueur de toutes les lignes de délai (de 0,25× à 3× selon le modèle). Quand on le tourne, le son glisse doucement, sans craquement. |
| DECAY | Temps de réverbération (RT60), indépendant de SIZE. HALL : 0,4 à 30 s ; PLATE : 0,3 à 20 s ; ROOM : 0,15 à 6 s ; BEADS : 0,3 à 25 s. |
| PRE-DELAY | 0 à 500 ms. Si une horloge arrive sur CLOCK, le bouton choisit une fraction de la période : 0, 1/16, 1/8, 1/6, 1/4, 1/3, 1/2, 3/4 ou 1. |
| MIX | Sec → humide, à puissance constante. |
| DAMP | Coupe-haut dans la boucle (DARK → OPEN). |
| LOW CUT | Coupe-bas dans la boucle, de 20 Hz à 1 kHz. |
| DIFFUSION | Coefficients des passe-tout : peu diffus, on entend des échos granuleux ; très diffus, le son devient lisse. |
| WIDTH | Largeur stéréo du signal humide (M/S) : MONO → normal (midi) → WIDE. |
| MOD RATE / MOD DEPTH | Vitesse (0,05 à 5 Hz) et profondeur de la modulation des délais, pour un effet chorus dans la queue. |
| MODEL | Choix du modèle : HALL, PLATE, ROOM ou BEADS (une LED par modèle). Le changement se fait par un fondu d'environ 10 ms. Le modèle est mémorisé. |
| FREEZE | Fige la queue indéfiniment : l'entrée est coupée et la boucle n'a plus de pertes. Le bouton bascule l'état ; la porte FREEZE inverse l'état tant qu'elle est haute. |

Modèles :
- **HALL** : grandes longueurs, queue lisse et lente.
- **PLATE** : longueurs de la plaque de Dattorro, dense et brillante.
- **ROOM** : courte, avec 6 réflexions précoces.
- **BEADS** : les chiffres d'origine de Beads (SIZE au milieu de sa course ≈ taille d'origine).

## Jacks

- Rangée CV (±5 V ajoute ou retire toute la course du bouton) : SIZE, DECAY, PRE-DLY, DAMP, LO CUT, DIFF, MOD (profondeur).
- MIX (CV), FREEZE (porte), CLOCK (impulsions, pour synchroniser le pré-délai).
- IN L, IN R (IN R est normalisé sur IN L : une source mono donne une sortie stéréo), OUT L, OUT R.

Niveaux : en entrée, ±9,4 V correspondent à la pleine échelle du convertisseur. En sortie, la pleine échelle donne ±8,9 V. Un limiteur doux agit au-dessus d'environ ±6,7 V.

## Électronique

- **Raspberry Pi Pico 2** (RP2350, FPU, 520 Ko de RAM), monté sur barrettes femelles. 256 Ko de RAM servent aux délais (16 bits, comme Beads).
- **PCM1808** (CAN 24 bits). Il est maître I2S : un oscillateur 12,288 MHz donne 256 × 48 kHz. Le Pico et le **PCM5102A** (CNA, PLL interne sur BCK) sont tous deux esclaves de ses horloges BCK et LRCK. On évite ainsi la gigue d'une horloge fabriquée par le Pico (le Pico ne peut pas produire exactement 12,288 MHz).
- Entrées audio : inverseur TL074 (gain −0,16), puis liaison 2,2 µF vers le PCM1808. Sorties : filtre 470 Ω / 2,2 nF, puis inverseur TL074 (gain −3), puis 1 kΩ.
- 8 CV : inverseur (gain −0,15) centré sur 1,63 V, écrêtage BAT54S entre 0 et 3,3 V. Les 10 potentiomètres et les 8 CV passent par 3 × 74HC4051 vers les 3 entrées ADC du Pico.
- FREEZE et CLOCK : transistor MMBT3904 en inverseur.
- Alimentations : AMS1117-5.0 (12 V → 5 V, Pico via une Schottky), filtre RC → 5 V analogique du PCM1808, AMS1117-3.3 → 3,3 V propre du codec.
- Consommation estimée : +12 V ≈ 110 mA, −12 V ≈ 20 mA.

État : schéma + façade + firmware prêts ; carte placée, à router.

## Firmware

`firmware/octavio_stereoreverb/` : `octavio_stereoreverb.ino` (Arduino) et `stereo_reverb.h` (le moteur de réverbe, en C++ portable).

1. Arduino IDE : installer le cœur « Raspberry Pi Pico/RP2040/RP2350 » d'Earle Philhower (version 4.x ou plus récente).
2. Carte « Raspberry Pi Pico 2 », Optimize « Fast (-O3) ».
3. Brancher le Pico en USB en tenant BOOTSEL, puis Téléverser.

Le cœur 0 fait l'audio (blocs de 32 échantillons). Le cœur 1 lit les boutons, les CV et la façade.

**Calibration des CV** : tenir MODEL + FREEZE pendant la mise sous tension, sans rien brancher dans les jacks CV. Toutes les LED clignotent 3 fois, puis la calibration est enregistrée.

## Test sur ordinateur

`test/render.cc` fait tourner exactement le même moteur sur un ordinateur :

```
cd test
g++ -O2 -std=c++11 -I../firmware/octavio_stereoreverb render.cc -o render && ./render
```

Le programme écrit une démo WAV par modèle (copies dans `sons/`), puis mesure les RT60, le FREEZE, la synchro du pré-délai et la stabilité (60 s de réglages au hasard). Le dossier `test/stubs/` permet aussi de compiler le `.ino` sur ordinateur, avec des en-têtes Arduino factices.

Résultats (rev 0.1) :
- RT60 mesurés avec DECAY à 0,55 : HALL 4,8 s, PLATE 3,3 s, ROOM 1,2 s, BEADS 3,8 s.
- FREEZE : +0,3 dB après 19 s, donc la queue tient.
- Pré-délai synchronisé : 125 ms pour 1/4 à 120 BPM.
- Test aléatoire : aucun NaN, crête de sortie ≤ 1,0.

## À vérifier avant fabrication

- Le firmware n'a pas encore été compilé avec le vrai cœur arduino-pico, seulement sur ordinateur avec des en-têtes factices. Il utilise deux instances I2S esclaves, `I2S(INPUT)` et `I2S(OUTPUT)`, qui partagent BCK et LRCK. La broche DIN doit être juste avant BCK et LRCK (GP15, GP16, GP17).
- Codes LCSC à choisir pour : PCM1808PWR, PCM5102APWR, l'oscillateur 12,288 MHz 3225, 74HC4051D, AMS1117, BAT54S, MMBT3904, les boutons tactiles à tige haute.
- Valeurs des condensateurs du PCM5102A (CAPP/CAPM, VNEG, LDOO à 2,2 µF) : à confirmer avec la fiche technique de TI.
