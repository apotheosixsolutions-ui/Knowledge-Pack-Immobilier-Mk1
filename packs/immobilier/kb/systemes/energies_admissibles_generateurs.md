---
id: immo:kb:energies_admissibles_generateurs
titre: Énergies admissibles par type de générateur
nature: modele_donnees
concepts:
- immo:c:generateur
- immo:c:energie
mots_cles:
- énergie
- générateur
- PAC fioul
- admissible
- bloquant
sources:
- id: src:ademe-observatoire-dpe
  ref: enum type_generateur_ch et type_generateur_ecs, colonne enum_type_energie_id
- id: src:ademe-observatoire-dpe
  ref: svc_controle_coherence/controle_coherence (commit 1ecc4f27)
resume: 'Chaque type de générateur (chauffage : 184 valeurs ; ECS : 146) liste ses énergies admissibles. Énergie déclarée hors liste : bloquant pour le chauffage, signalé comme futur bloquant pour l''ECS.
  Ex. : PAC → électricité ; chaudière gaz à condensation → gaz naturel ; poêle à granulés → granulés.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Contenu
Les tables officielles `type_generateur_ch` et `type_generateur_ecs` portent la colonne `enum_type_energie_id` (énergies admissibles). Le contrôle `controle_coherence_energie_vs_generateur` rejette toute combinaison hors liste (bloquant en chauffage).

## Transposition
Les concepts de générateurs de l'ontologie sont reliés aux codes ADEME par des sélecteurs ; `Pack.admissible_energies()` en déduit les énergies admissibles. Règles `immo:r:energie_incompatible_generateur_chauffage` et `…_ecs`. Une « PAC au fioul » dictée signale en général une confusion d'appareil (chaudière fioul + PAC d'appoint ?) : la règle pose la question, elle ne choisit pas.
