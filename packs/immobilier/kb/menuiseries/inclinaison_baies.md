---
id: immo:kb:inclinaison_baies
titre: Inclinaison des baies
nature: methode_terrain
concepts:
- immo:c:baie
- immo:c:horizontal
- immo:c:fenetre_de_toit
mots_cles:
- inclinaison
- 25°
- 75°
- verticale
- horizontale
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: p.65
- id: src:mte-arrete-2021-03-31-methodes-annexe1-3cl
  ref: p.23
- id: src:ademe-observatoire-dpe
  ref: enum inclinaison_vitrage
resume: 'Inclinaison par rapport à l''horizontale : classes <25°, 25°–75°, ≥75° (guide). Pour le calcul des U : verticale si ≥ 75°, horizontale si < 75° (méthode). Nomenclature ADEME : inf25°, 25°-75°,
  sup75°, horizontal.'
fiabilite: elevee
validation: verifie_source
niveau: etendu
---
## Ce que disent les sources
- Guide p.65 : « L'inclinaison de la paroi par rapport à l'horizontale est définie parmi les valeurs [<25°], [25°≤ <75°], [≥75°]. »
- Méthode p.23 (calcul des U) : « Paroi verticale = angle par rapport à l'horizontal ≥ 75° ; Paroi horizontale = angle par rapport à l'horizontal < 75° ».
- Nomenclature `ademe.inclinaison_vitrage` : 1 inf25°, 2 25°-75°, 3 sup75°, 4 horizontal.

## Incertitude
La règle exacte d'attribution de l'orientation « horizontal » (code 5 de `ademe.orientation`) n'a pas été trouvée explicitement : voir le rapport d'incertitudes.
