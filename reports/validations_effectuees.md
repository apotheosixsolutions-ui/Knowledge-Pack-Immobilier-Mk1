# Validations effectivement réalisées

> Ce rapport distingue ce qui a été **vérifié** (et comment) de ce qui ne l'a pas été. Dernière exécution :
> 2026-12-14, pack 0.1.0.

## 1. Validation automatique du pack — `tools/kp/validate.py`

Résultat : **réussie**, 1 440 contrôles, 0 erreur, 2 avertissements (détail : `reports/evaluation/validation.json`).

| Section | Contrôles | Ce qui est vérifié |
|---|---|---|
| schemas | 11 | les schémas du niveau A sont des JSON Schema 2020-12 valides |
| manifeste | 1 | `pack.yaml` conforme |
| sources | 35 | registre conforme ; toute source citée par un élément existe |
| ontologie | 772 | concepts conformes, parent existant, absence de cycle, correspondances ADEME non vides ; relations |
| nomenclatures | 55 | tables conformes, codes uniques |
| lexique | 278 | termes conformes ; concepts, sources, cibles de confusion existants ; `observe_terrain` absent du niveau B |
| champs | 111 | dictionnaire conforme ; concepts, nomenclatures, cibles existants ; obligations conditionnelles dans le langage autorisé |
| regles | 52 | conformité, langage restreint, portée et champs existants, concepts cités existants, **141 jeux d'essai** (68 déclenchements, 73 non-déclenchements) |
| kb | 39 | en-têtes conformes ; concepts, sources et règles citées existants (motifs compris) |
| corpus | 42 | cas conformes ; termes, règles, concepts attendus existants ; relevés attendus conformes au schéma ; **aucun recouvrement de 6-grammes** entre le jeu test et dev / exemples du lexique / fiches / règles |
| exemples | 1 | relevé d'exemple conforme et marqué synthétique |
| generes | 3 | schéma de relevé, dictionnaire, distributions `build/` et rapport de couverture à jour |
| harvest | 39 | fichiers moissonnés présents ; empreinte SHA-256 identique à l'original pour les copies à l'identique |

Avertissements restants (assumés) : source `src:decrets-2020-1609-1610` enregistrée mais jamais citée
(texte inaccessible) ; forme « W » partagée entre ouest et watt.

Défauts réels trouvés par le validateur et corrigés pendant la mission : 3 libellés de concepts mal
analysés (YAML : virgule dans une parenthèse non protégée, qui créait des clés parasites) ; 3 références à
des règles par motif dans une fiche ; booléens implicites YAML (« NO » = nord-ouest lu comme `false`),
corrigés dans le chargeur.

## 2. Tests unitaires — `python3 -m pytest tests`

**37 tests réussis** : nombres en toutes lettres (12 cas), unités jamais inventées, marqueurs de correction
et de doute, confusions jamais remplacées, homographe « est », casse et pluriels ; toutes les règles et leurs
jeux d'essai ; refus des expressions dangereuses du langage de règles (6 tentatives) ; non-modification du
relevé par la validation ; distinction impossibilité / inhabituel ; validation complète ; recherche ;
budget de contexte ; corpus ; mécanisme d'extension (gabarit neutre, compléments, surcharge tracée, 3 refus).

## 3. Évaluation sur corpus synthétique

Voir `reports/evaluation_corpus.md` (première exécution du jeu test conservée, corrections documentées).

## 4. Vérifications manuelles dans les sources (lecture directe)

Chaque fait daté, chiffré ou réglementaire utilisé dans les règles et fiches a été relu dans la source
consultée, avec la page ou la localisation indiquée dans `sources[].ref`. Exemples de vérifications
ayant conduit à des corrections :

| Vérification | Résultat |
|---|---|
| Coefficient b des parois sur local non chauffé | page corrigée (guide p.56, et non 57) |
| Hypothèses d'isolation par défaut ; métrés des ponts thermiques | guide p.61 |
| Définition de la surface habitable ; surface de référence | guide p.49 et p.48 (arrêté du 25/03/2024) |
| Porte / porte-fenêtre (60 % de vitrage) | guide p.63 |
| Photovoltaïque (1,6 m² par module, preuves) | guide p.78 et p.95 |
| Mur / plancher haut (75°), effet Joule ; inclinaison des baies | méthode 3CL p.12 et p.23 |
| Matériaux anciens | méthode 3CL § 18.3 p.136 |
| Versions DPE 2.6 / 2.7 et dates | CHANGELOG ADEME |
| Facteur de conversion électricité 2,3 → 1,9 → 1,7 | FAQ du ministère (mise à jour du 26/08/2026) |
| Contrôles de cohérence officiels transposés | code `controle_coherence.py` lu (sans exécution), commit 1ecc4f27 |
| « Saisir 0 si absent » pour les ponts thermiques (affirmation antérieure) | **non trouvée dans les sources** : retirée du libellé du champ |

## 5. Ce qui n'a PAS été validé

- **Aucune validation professionnelle** (diagnostiqueur certifié) : aucun élément n'a le statut
  `valide_professionnel`.
- **Aucun modèle de langage** n'a été évalué avec ou sans le pack.
- **Aucune dictée réelle** : variantes orales et confusions non confrontées à un moteur ASR réel.
- Textes de Légifrance non consultés (protection anti-robot).
- Conformité juridique des fiches réglementaires : fiches d'information, pas d'avis juridique.
