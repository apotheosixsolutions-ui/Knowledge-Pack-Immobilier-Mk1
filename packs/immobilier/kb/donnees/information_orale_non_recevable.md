---
id: immo:kb:information_orale_non_recevable
titre: 'Information orale : non utilisable sans justificatif ni constat'
nature: methode_terrain
concepts:
- immo:c:information_orale
- immo:c:justificatif
mots_cles:
- dire du propriétaire
- déclaration orale
- opposabilité
- relevés non acceptés
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: p.10 et p.41 ; annexe 1, tableaux de référencement (colonne « Relevés non acceptés »)
resume: 'Depuis 2021 le DPE est opposable : toute hypothèse doit être justifiée. Les informations sur simple déclaration orale du propriétaire ou du mandataire ne sont pas utilisables sans justificatif
  ou sans vérification (observation) du diagnostiqueur.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que dit la source
- p.10 : « Référencement des données opposable. Toutes les hypothèses prises doivent être justifiées » ; « Les informations sur simple déclaration orale du propriétaire ne sont pas utilisables ».
- p.41 : « Les informations orales données par le mandataires ne pourront pas être utilisées sans justificatif, ou sans vérification (observation) du diagnostiqueur. »
- Annexe 1 : « Information orale » figure dans la colonne « Relevés non acceptés » de nombreuses données d'entrée (année de construction, altitude, surface, photovoltaïque…).

## Usage dans le relevé
- Une valeur issue d'une déclaration orale est enregistrée avec `provenance: declare` — jamais `observe` ni `documente`.
- Le contrôle automatique `immo:r:auto.provenance_declaree` la signale et demande un justificatif ou un constat.
- La dictée « d'après le propriétaire », « selon l'occupant », « il paraît que » est un indice de provenance déclarée (lexique : `immo:t:dire_proprietaire`).

## Limites
Le pack trace la provenance ; il ne décide pas de la recevabilité finale, qui reste de la responsabilité du diagnostiqueur.
