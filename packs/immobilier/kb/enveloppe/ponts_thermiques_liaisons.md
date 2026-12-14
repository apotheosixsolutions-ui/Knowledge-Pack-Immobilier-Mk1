---
id: immo:kb:ponts_thermiques_liaisons
titre: Ponts thermiques pris en compte et métrés
nature: methode_terrain
concepts:
- immo:c:pont_thermique
- immo:c:pt_plancher_bas_mur
- immo:c:pt_plancher_intermediaire_mur
- immo:c:pt_plancher_haut_mur
- immo:c:pt_refend_mur
- immo:c:pt_menuiserie_mur
mots_cles:
- pont thermique
- liaison
- métré
- seuil
- tableau
- refend mitoyen
- fenêtre de toit
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: p.61-63
resume: 'Liaisons 3CL : plancher bas/mur (y compris seuils des portes), plancher intermédiaire/mur, plancher haut/mur, refend/mur, menuiserie/mur (périmètre du tableau ; côtés et haut pour les portes).
  Moitié de la valeur si la paroi ne sépare pas deux volumes du lot. Ponts sur circulation (appartements) et fenêtres de toit négligés. Métrés obligatoires.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que dit la source (guide p.61-63)
- Seuls les ponts thermiques entre parois lourdes ou entre une paroi et une menuiserie sont conservés. « Ne pas remplir les métrés de ponts thermiques bloquera le calcul. Cette donnée d'entrée entre dans le champ de l'opposabilité. »
- Plancher bas/mur : ajouter la longueur des seuils des portes et portes-fenêtres.
- Plancher intermédiaire/mur et refend/mur : la moitié de la valeur lorsque la paroi ne sépare pas deux niveaux / volumes du lot. Refend interne ou mitoyen. Ponts des parois sur circulation négligés pour les appartements et les immeubles.
- Menuiserie/mur : fenêtres = tout le périmètre du tableau ; portes et portes-fenêtres = côtés et haut (le seuil relève du plancher). Ponts des fenêtres de toit négligés.
- Porte ou porte-fenêtre : vitrage ≥ 60 % de la surface → porte-fenêtre avec soubassement (p.63).

## Usage dans le relevé
Collection `ponts_thermiques` (liaison, parois, longueur). La règle `immo:r:pont_thermique_paroi_incompatible` contrôle la cohérence liaison / parois.
