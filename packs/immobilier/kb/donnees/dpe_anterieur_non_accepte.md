---
id: immo:kb:dpe_anterieur_non_accepte
titre: 'DPE antérieur : relevé non accepté'
nature: methode_terrain
concepts:
- immo:c:dpe_anterieur
- immo:c:justificatif
mots_cles:
- ancien DPE
- DPE antérieur
- relevés non acceptés
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: annexe 1, p.82 et suivantes (colonne « Relevés non acceptés »)
resume: Dans les tableaux de référencement des données, le « DPE antérieur » figure parmi les relevés non acceptés (avec l'information orale) pour de nombreuses données d'entrée.
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que dit la source
L'annexe 1 du guide liste, pour chaque donnée d'entrée, les justificatifs de priorité 1 à 3 et les « relevés non acceptés ». « DPE antérieur » et « Information orale » y apparaissent notamment pour l'altitude, l'année de construction, la surface et la production photovoltaïque.

## Usage dans le relevé
Règle `immo:r:justificatif_dpe_anterieur` : un justificatif décrit comme un DPE est signalé. La dictée « d'après l'ancien DPE… » doit donner une provenance `declare` ou `documente` avec signalement, jamais une valeur considérée comme vérifiée.
