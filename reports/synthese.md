# Synthèse de la mission — Knowledge Pack Immobilier Mk1, phase I

Branche : `claude/beautiful-davinci-xp9siu` — pack 0.1.0 — connaissances gelées au 2026-12-14.

## 1. Ce qui a été livré

| Livrable demandé | Réalisation | Où |
|---|---|---|
| Pack structuré | pack de niveau B conforme aux schémas génériques du niveau A, chargeable et validé | `packs/immobilier/`, `core/schemas/` |
| Lexique | 278 termes ; synonymes, abréviations, variantes orthographiques et orales, confusions (avec cible, risque, changement de sens) ; origine de chaque variante | `lexicon/` |
| Ontologie | 375 concepts, hiérarchie `est_un`, 22 relations typées, correspondances par sélecteurs vers les nomenclatures ADEME | `ontology/` |
| Nomenclatures | 47 tables officielles extraites mécaniquement du modèle ADEME 10.1.0 + 8 de terrain (provenance, statuts, unités, secteurs d'orientation…) | `nomenclatures/` |
| Schémas de données | relevé de terrain : 14 collections, 111 champs, champs requis selon le contexte ; valeur enveloppée (provenance / canal / statut / confiance / extrait / alternatives / corrections) ; schéma JSON généré | `schemas/`, `core/schemas/valeur.schema.json` |
| Règles de validation | 52 règles déclaratives (5 niveaux : impossibilité, anomalie probable, inhabituel, manquant, ambiguïté) + contrôles automatiques ; langage portable et sûr ; 141 jeux d'essai | `rules/`, `tools/kp/rules.py`, `docs/regles.md` |
| Base documentaire | 39 fiches sourcées à la page, recherche BM25 + concepts | `kb/`, `tools/kp/retrieve.py` |
| Registre des sources | 34 sources : statut de consultation, autorité, licence, localisation, restrictions, incertitudes ; empreintes SHA-256 | `sources/`, `harvest/` |
| Corpus de test | 28 dictées synthétiques (dev / test) avec transcription bruitée, attendu, justification ; indépendance contrôlée | `corpus/`, `tools/kp/evaluate.py` |
| Version compacte | `build/compact` (173 Ko, noyau ≈ 490 jetons) et `build/full` | `build/` |
| Outils de validation | validateur (1 440 contrôles), 37 tests, banc d'évaluation avec / sans pack | `tools/kp/`, `tests/` |
| Documentation d'intégration | contrat générique (ASR, contextualisation, extraction, validation, recherche, applications) | `docs/contrat_integration.md` |
| Documentation de mise à jour | versionnement, procédure, échéances réglementaires | `docs/maintenance.md` |
| Rapport de couverture | généré | `reports/couverture.md` |
| Rapport des validations réalisées | | `reports/validations_effectuees.md` |
| Liste des incertitudes | | `reports/incertitudes.md` |
| Guide Beuneche | documents, questions, situations, ce qui ne peut venir que du cabinet | `docs/guide_collecte_beuneche.md` |
| README | | `README.md` |

## 2. Résultats mesurés

- Validation complète du pack : réussie (0 erreur).
- Tests : 37 / 37.
- Corpus test (composants déterministes, sans modèle) :
  - rappel des termes : 97,7 % sur la dictée propre et 93,2 % sur la transcription bruitée, contre 79,5 % et 75,0 % avec les seuls termes canoniques ;
  - signalements : précision et rappel à 86,7 % à la première exécution, puis 100 % après correction de trois erreurs d'attendu et d'une lacune du schéma (documentées) ;
  - aucun signalement interdit.
- Performances (Python, un cœur) :
  - sélection de contexte : 4 ms ;
  - validation d'un relevé complet : 8 ms ;
  - mémoire : 24 Mo.

## 3. Points d'attention

1. **Aucune donnée réelle** : variantes orales et confusions sont synthétiques ; le niveau C est un gabarit vide.
2. **Aucune validation professionnelle** : 25 règles `a_valider_par_professionnel`, 5 `hypothese`.
3. **Aucun modèle de langage évalué** : le protocole avec / sans pack est prêt mais n'a pas été exécuté.
4. **Légifrance inaccessible** (anti-robot, non contourné) : textes cités via les sources consultées.
5. **Transition réglementaire au 01/01/2027** (DPE 2.7, facteur électricité 1,7) : pack aligné sur le modèle
   10.1.0 ; à revoir à chaque version du modèle ADEME.
6. Écart entre tranches de construction du guide et de la nomenclature ADEME : nomenclature retenue.

## 4. Prochaines étapes recommandées

1. Collecte auprès du cabinet (guide fourni) puis construction de l'extension `extensions/beuneche`.
2. Relecture des règles et fiches par un diagnostiqueur certifié ; passage des éléments validés en
   `valide_professionnel`.
3. Évaluation d'un ou deux petits modèles locaux avec et sans le pack (`tools/kp/evaluate.py prompts/score`),
   sur dictées réelles anonymisées.
4. Calibrage du budget de jetons avec le tokeniseur du modèle retenu.
5. Extension du périmètre : DPE collectif, puis autres diagnostics (amiante, électricité, gaz…) selon le
   même modèle de pack.

## 5. Historique des étapes (commits)

| Étape | Contenu |
|---|---|
| HARVEST | extraction reproductible du dépôt ADEME `observatoire-dpe` ; moisson des 29 documents web officiels |
| REFINE / STRUCTURE | schémas niveau A, registre des sources, ontologie, nomenclatures, lexique, dictionnaire de relevé, règles, fiches |
| VALIDATE | normaliseur, appariement, recherche, distributions, corpus, évaluation, validateur, tests, extension, rapports |
