# Façades 1U en aluminium anodisé noir

Pour un noir plus profond que le masque noir des façades en circuit imprimé. Un dossier par façade.

| Fichier | À quoi il sert |
|---|---|
| `*-decoupe.dxf` | Contour et perçages, 1:1 en mm |
| `*.step` | Modèle 3D de la plaque (aluminium 1,6 mm), obligatoire chez JLC |
| `*-impression.pdf / .svg / -1200dpi.png` | Option 2 : lettrage blanc à imprimer en UV (fond transparent, image = taille exacte de la façade) |
| `*-laser-bandes.pdf / .svg` | Option 2 : les deux bandes latérales, gravées au laser pour enlever l'anodisation (alu brut microbillé, look Moog) |
| `*-gravure.pdf / .svg` | Option 3 : en noir, les zones à graver au laser (l'alu mis à nu donne un lettrage argenté et de vraies bandes alu) |
| `*-plan-UV.pdf` / `*-plan-LASER.pdf` | Plan 2D : tableau des trous (origine en haut à gauche), matière, finition, notes |

DUAL VCA : il en faut 2.

## Option 2a : JLC (CNC ou tôlerie)
1. jlccnc.com : choisir **Sheet metal** (découpe laser de tôle, souvent moins cher pour une plaque plate) ou **CNC machining**.
2. Déposer un zip par façade avec : le `.step` (obligatoire), le `-plan-UV.pdf` et le `-decoupe.dxf`.
3. Matière : aluminium 5052 ou 6061, 1,6 mm. Finition : **anodizing black** (*Anodizing* noir). Si l'option microbillage (*bead blasting*) est proposée, c'est elle qui donne l'aspect satiné.
4. Dans *Surface Treatment*, ajouter l'impression (*silkscreen* / *UV printing*) blanche avec le `-impression.pdf`, et le marquage laser (*laser marking*) avec le `-laser-bandes.pdf`.

## Option 2b : Front Panel Express (Seattle)
1. Télécharger Front Panel Designer, nouvelle façade : aluminium anodisé noir, 1,6 mm, taille du tableau.
2. Importer `-decoupe.dxf` pour les perçages (ou les recopier depuis le tableau du plan).
3. Ajouter l'impression UV avec `-impression-1200dpi.png`, placée à 0,0 (l'image a exactement la taille de la façade).

## Option 3 : gravure laser
Même façon que l'option 2a ou 2b, mais avec *laser marking / laser engraving* au lieu de l'impression, le fichier `-gravure.pdf` et le `-plan-LASER.pdf`.

## À savoir
- Épaisseur 1,6 mm, comme les façades en circuit imprimé : les jacks et potards se vissent de la même façon.
- Les positions viennent toujours des captures d'écran : passer le gabarit papier (`../gabarits-1U-1-1.pdf`) avant de commander.
- Pour comparer à bas prix : commander d'abord seulement le DUAL VCA dans chaque version.

## Commande rapide JLC (le plus noir)
Le dossier `JLC-UV/` contient, pour chaque façade, un zip prêt à déposer (`.step` + `.dxf` + plan en anglais) et les dessins de finition. JLC n'accepte que des DXF/DWG pour ces dessins :
- `-UV-et-laser.dxf` : tout en un (calque UV_PRINT_WHITE pour l'impression blanche, calque LASER_REMOVE_ANODIZING pour les bandes, contour de référence en rouge). C'est celui à mettre sous *UV Printing* → *Drawing Required*.
- `-impression-UV.dxf` et `-laser-bandes.dxf` : les mêmes, séparés, si JLC permet d'ajouter le *Laser marking* comme deuxième finition.
