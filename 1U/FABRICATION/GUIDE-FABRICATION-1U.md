# Commander les façades 1U chez JLCPCB

Un fichier zip par façade (5 fichiers dedans : cuivre, masque, sérigraphie, contour, perçages).

| Fichier | Façade | Taille (mm) |
|---|---|---|
| octavio-1u-usb-facade-gerber.zip | USB | 20,0 × 39,65 |
| octavio-1u-scope-facade-gerber.zip | SCOPE | 80,9 × 39,65 |
| octavio-1u-noise1u-facade-gerber.zip | NOISE TOOLS | 111,4 × 39,65 |
| octavio-1u-vca1u-facade-gerber.zip | DUAL VCA (il en faut 2) | 40,3 × 39,65 |
| octavio-1u-fx1u-facade-gerber.zip | STEREO FX | 121,58 × 39,65 |
| octavio-1u-mult1u-facade-gerber.zip | MULT | 70,8 × 39,65 |
| octavio-1u-out1u-facade-gerber.zip | OUTPUT | 40,3 × 39,65 |
| octavio-1u-att1u-facade-gerber.zip | ATT / INV | 141,9 × 39,65 |

## Options (pour chaque zip)
- *Base material* **FR-4** (moins cher que l'aluminium, très courant pour les façades Eurorack), *Layers* **2**, *Thickness* **1,6 mm**
- *Solder mask* **Matte black** (sinon Black), *Silkscreen* **White**, *Surface finish* **HASL lead free**
- Façades tout en noir : pas de bandes argent sur les côtés, aucun cuivre visible sur le devant
- Les découpes de l'écran (SCOPE) et de l'USB sont dans le contour : JLC les fraise (coins arrondis d'environ 0,5 mm, sans importance ici).

## Avant de commander
1. Imprimer `../gabarits-1U-1-1.pdf` à 100 % et le poser sur les vrais modules.
2. Ouvrir `apercu-gerbers-1U.png` : c'est la relecture des Gerbers, ce que l'usine va recevoir.
3. Pour un premier essai pas cher : commander d'abord 1 ou 2 façades (ex. DUAL VCA et MULT, seulement des jacks), vérifier, puis le reste.
