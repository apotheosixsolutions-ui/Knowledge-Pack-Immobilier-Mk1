---
id: immo:kb:adjacences_et_parois
titre: Types d'adjacence et parois autorisées
nature: modele_donnees
concepts:
- immo:c:espace_adjacent
- immo:c:paroi_opaque
mots_cles:
- adjacence
- vide sanitaire
- terre-plein
- comble
- local non chauffé
- type_paroi_autorise
sources:
- id: src:ademe-observatoire-dpe
  ref: enum type_adjacence (colonnes type_paroi_autorise, local_non_chauffe)
- id: src:ademe-observatoire-dpe
  ref: svc_controle_coherence/controle_coherence (commit 1ecc4f27)
resume: 'La table officielle type_adjacence (22 valeurs) précise pour chaque adjacence les parois autorisées : un vide sanitaire ou un terre-plein ne concerne qu''un plancher bas, un comble qu''un plancher
  haut ; l''extérieur concerne toutes les parois. Écart = contrôle critique.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Contenu
La nomenclature `ademe.type_adjacence` (extraite dans `nomenclatures/officielles/`) associe à chaque adjacence les types de paroi autorisés (`mur`, `plancher_bas`, `plancher_haut`, `baie_vitree`, `porte`). Exemples : extérieur → toutes ; paroi enterrée → plancher bas, mur ; vide sanitaire → plancher bas. Le contrôle de cohérence officiel signale comme **critique** toute paroi dont le type n'est pas autorisé pour l'adjacence déclarée.

## Usage
Règle `immo:r:adjacence_incompatible_paroi` (fonction `adjacence_autorisee`, calculée à partir de la table) : détecte notamment « plancher bas sur combles » (inversion bas / haut à la dictée).
