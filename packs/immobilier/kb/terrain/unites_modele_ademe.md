---
id: immo:kb:unites_modele_ademe
titre: Unités attendues par le modèle de données officiel
nature: modele_donnees
concepts:
- immo:c:unite
- immo:c:epaisseur
mots_cles:
- cm
- mm
- m²
- unité
- surface totale
- épaisseur
sources:
- id: src:ademe-observatoire-dpe
  ref: modele_donnee.xlsx (descriptions des variables)
resume: 'Modèle ADEME : épaisseurs de structure et d''isolant en cm (isolants multiples : épaisseurs sommées), altitude et longueur de pont thermique en m ; surface_porte et surface_totale_baie sont des
  surfaces TOTALES (nombre × unitaire). Le relevé du pack stocke l''unité exprimée et convertit vers l''unité de référence.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que disent les descriptions du modèle
- `epaisseur_structure` : « épaisseur de la partie structure de la paroi (sans l'isolation intérieure ou extérieure) (cm) ».
- `epaisseur_isolation` : « (si plusieurs isolant différents sommer leurs épaisseurs) (cm) ».
- `l` : « longueur du pont thermique (m) » ; `altitude` : « (m) ».
- `surface_porte` : « surface totale de portes déclaré (nb_porte x surface unitaire de porte…) ».
- `surface_paroi_opaque` : « sans baies vitrées sans portes ».

## Conséquences pour le pack
- Le relevé du pack ne fixe pas d'unité de saisie : chaque valeur garde l'unité exprimée (`unite`) ; l'unité de référence du dictionnaire est le mètre (m, m², m³), convertie à la demande.
- Une valeur dictée sans unité n'est jamais convertie (`immo:r:auto.unite_absente`).
- Les surfaces de baies et de portes du pack sont **unitaires** (avec `nombre`) : multiplier pour une correspondance ADEME.
