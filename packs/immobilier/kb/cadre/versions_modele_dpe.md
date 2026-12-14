---
id: immo:kb:versions_modele_dpe
titre: Versions du modèle de données DPE et des contrôles de cohérence
nature: modele_donnees
concepts:
- immo:c:dpe
mots_cles:
- version
- DPE 2.6
- DPE 2.7
- modèle 10.1.0
- contrôle de cohérence
sources:
- id: src:ademe-observatoire-dpe
  ref: versions.yml ; svc_controle_coherence/CHANGELOG_controle_coherence.md
resume: 'Modèle DPE 10.1.0 (DPE 2.7) du 06/11/2026 ; contrôles de cohérence DPE 1.25.2 (02/12/2026). DPE 2.6 valide jusqu''au 31/12/2026 inclus, DPE 2.7 à partir du 01/01/2027 : ne pas mélanger les versions.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
periode:
  valide_du: '2026-11-06'
  version_reglementaire: modèle DPE 10.1.0 / DPE 2.7
---
## Ce que disent les sources
- `versions.yml` du dépôt officiel : modèle DPE **10.1.0** (« DPE 2.7 », 06/11/2026), contrôle de cohérence DPE **1.25.2** (02/12/2026), audit 6.1.0.
- Journal des contrôles : « Les versions DPE 2.6 et Audit 2.5 sont valides jusqu'au 31/12/2026 inclus » ; « Les versions DPE 2.7 et Audit 2.6 prennent effet au 01/01/2027 ».
- `enums.json` : 2.6 = « changement du facteur de conversion en ep de l'électricité » ; 2.7 = « changement de pef elec, à l'epbd et aux nouvelles techno ».

## Usage dans le pack
- Les nomenclatures officielles extraites (`nomenclatures/officielles/`) correspondent au modèle 10.1.0 : certaines valeurs ne concernent que DPE 2.7.
- La date de gel des connaissances du pack (14/12/2026) précède le basculement du 01/01/2027 : toute règle dépendante de la version doit porter une `periode`.

## Limites
- Le pack ne calcule pas le DPE et ne produit pas de XML conforme au modèle : la correspondance ADEME du dictionnaire de données est indicative.
