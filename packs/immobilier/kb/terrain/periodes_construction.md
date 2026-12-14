---
id: immo:kb:periodes_construction
titre: 'Périodes de construction : nomenclature et tranches du guide'
nature: modele_donnees
concepts:
- immo:c:periode_construction
mots_cles:
- période
- avant 1948
- 1948-1974
- après 2021
- année de construction
sources:
- id: src:ademe-observatoire-dpe
  ref: enum periode_construction
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: annexe 1, p.82
resume: 'Nomenclature officielle : avant 1948, 1948-1974, 1975-1977, 1978-1982, 1983-1988, 1989-2000, 2001-2005, 2006-2012, 2013-2021, après 2021. Le guide demande l''année exacte si possible et liste des
  tranches légèrement différentes (« Avant 1974 », « à partir de 2013 »).'
fiabilite: moyenne
validation: a_valider_par_professionnel
niveau: noyau
---
## Ce que disent les sources
- Nomenclature `ademe.periode_construction` (modèle 10.1.0) : 10 périodes, d'« avant 1948 » à « après 2021 ».
- Guide, annexe 1 p.82 : « Année exacte si possible. A minima respecter la bonne tranche parmi les suivantes : Avant 1974 ; 1975 à 1977 ; 1978 à 1982 ; 1983 à 1988 ; 1989 à 2000 ; 2001 à 2005 ; 2006 à 2012, à partir de 2013 ». Justificatifs de priorité 1 : relevé de propriété, permis de construire ; priorité 2 : estimation du diagnostiqueur. Non acceptés : DPE antérieur, information orale.

## Écart constaté
Les tranches du guide 2024 ne distinguent pas « avant 1948 » et s'arrêtent à « à partir de 2013 », alors que la nomenclature 10.1.0 sépare « avant 1948 » et « 2013-2021 / après 2021 ». Le pack suit la nomenclature (source la plus récente du modèle) et signale l'écart (rapport d'incertitudes).

## Usage
Nomenclature `immo:n:terrain.annee_vers_periode` (bornes supposées incluses) et règle `immo:r:annee_periode_incoherentes`. Une décennie dictée (« années soixante-dix ») qui chevauche deux périodes reste `a_confirmer`.
