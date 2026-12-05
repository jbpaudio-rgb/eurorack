# Simulateur ocTavio Eurorack

Page web avec tous les modules (VCO, MIX, VCF, VCA, AD, ADSR, COMPLEX, STAGES, LFOs, NOISE TOOLS, ATT / INV, MULT, SPRING REVERB, S&H / LAG, RING MOD, STEREO REVERB, BRASS) dans un rack, façades générées depuis les fichiers KiCad, câbles à brancher au doigt et son en temps réel.

- Ouvrir `index.html` (avec `dsp.js` dans le même dossier) depuis un petit serveur web, ou la version publiée.
- **+ MODULE** ajoute des modules (plusieurs VCO, VCA…), **DÉPLACER** permet de les glisser d'une place ou d'une rangée à l'autre et de les retirer. Rangées de 104 HP, une nouvelle rangée apparaît au besoin.
- Trois rangées par défaut ; la troisième contient SPRING REVERB, S&H / LAG, RING MOD, STEREO REVERB et BRASS (le BRASS reçoit le VCO 3 et sort dans l'entrée 4 du MIX de sortie, à zéro au départ ; le patch de départ passe dans la réverbe à ressorts puis dans la STEREO REVERB, pré-délai calé sur le STAGES). **+ MODULE** propose maintenant tous les modules.
- STEREO REVERB utilise une copie JavaScript exacte du moteur du firmware (`stereo_reverb.h`) : même son que le module. Le haut-parleur du simulateur est mono, on y entend OUT L.
- Panneau **SIM** (pas un vrai module) : séquence/clavier (CV, GATE), sortie haut-parleurs (AUDIO), oscilloscope (SCOPE).
- Les sons viennent de modèles de comportement réglés sur nos simulations transistor (`source/engine.js`). Ce n'est pas une simulation composant par composant.
- `source/build_data.py` puis `source/build.py` (assemble `page.html` + `app.js` + `engine.js`) régénèrent la page quand une façade change ; `node source/test.js` rend 4 s du patch en WAV pour vérifier les niveaux.

- Tous les titres de façade ont la même taille (2,4 mm), comme sur les fichiers KiCad.
