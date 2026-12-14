# Architecture du Knowledge Pack

## 1. Trois niveaux

| Niveau | Contenu | Où | État |
|---|---|---|---|
| **A — universel** | Formats génériques : manifeste, source, concept, terme, nomenclature, règle, fiche, cas de test, valeur enveloppée, dictionnaire de champs ; outils génériques (chargement, langage d'expression, moteur de règles, normalisation, recherche, validation, build). Aucun contenu métier. | `core/schemas/`, `tools/kp/`, `tools/build/` | Réalisé |
| **B — immobilier** | Connaissances du diagnostic immobilier, périmètre initial DPE logement : sources, ontologie, nomenclatures, lexique, schéma de relevé, règles, fiches, corpus synthétique. | `packs/immobilier/` | Réalisé (v0.1.0) |
| **C — cabinet** | Vocabulaire et pratiques d'un cabinet (Beuneche), données réelles anonymisées. | `extensions/<cabinet>/` | **Mécanisme seulement** (`extensions/_template/`), pas de contenu sans données réelles |

Un autre domaine (ex. contrôle technique de chantier) se construit en créant un nouveau pack de niveau B
conforme aux schémas du niveau A, sans toucher au code.

## 2. Pivot : l'ontologie

Les identifiants de concepts (`immo:c:*`) relient tous les modules :

```
terme (immo:t:*) ──concept──▶ concept (immo:c:*) ◀──valeurs── champ du relevé
                                  │  est_un                    │
                                  ▼                            ▼
                      correspondance ADEME            règle (is_a, energie_admissible…)
                      (sélecteur sur nomenclature)    fiche KB (concepts: [...])
```

- Un terme ne porte pas sa propre définition : il hérite de celle du concept (une seule vérité).
- Une valeur de nomenclature officielle n'est jamais recopiée dans l'ontologie : le concept pointe vers
  les codes par un *sélecteur* (ex. tous les générateurs dont la catégorie open data est « PAC »), résolu
  au chargement et contrôlé par le validateur (sélecteur vide = erreur).

## 3. Modules du pack (niveau B)

| Module | Fichiers | Schéma | Contenu |
|---|---|---|---|
| Manifeste | `pack.yaml` | `manifest` | version, date de gel, versions réglementaires |
| Sources | `sources/registry.yaml`, `sources/harvest_web.yaml` | `source` | 34 sources, statut de consultation, licence, localisation précise |
| Moisson | `harvest/` | — | copies et conversions des sources réutilisables (SHA-256) |
| Ontologie | `ontology/*.yaml` | `concept` | 375 concepts, 22 types de relations |
| Nomenclatures | `nomenclatures/officielles/*.json`, `nomenclatures/terrain/*.yaml` | `nomenclature` | 47 tables ADEME + 8 de terrain |
| Lexique | `lexicon/*.yaml` | `term` | 278 termes, variantes avec origine |
| Schéma de relevé | `schemas/releve_logement.fields.yaml` → `.schema.json` | `fields`, `valeur` | 14 collections, 111 champs |
| Règles | `rules/*.yaml` | `rule` | 52 règles + contrôles automatiques |
| Base documentaire | `kb/<thème>/*.md` | `kb` | 39 fiches sourcées |
| Instructions | `prompts/noyau.md` | — | noyau ≤ 700 jetons pour petit modèle |
| Corpus | `corpus/dev`, `corpus/test` | `testcase` | 28 cas synthétiques |
| Exemple | `examples/*.json` | schéma de relevé | relevé synthétique complet |

## 4. Valeur enveloppée et statuts

Toute donnée du relevé est enveloppée (`core/schemas/valeur.schema.json`) :

- `valeur`, `unite`, `nomenclature{ref, code}` ;
- **deux axes distincts** : `canal` (dicté, saisi, importé, photo : *comment* l'information est arrivée)
  et `provenance` (mesuré, observé, documenté, déclaré, déduit, défaut, inconnu : *d'où* elle vient) ;
- `statut` : `renseigne`, `inconnu` (le diagnostiqueur ne sait pas), `non_renseigne` (pas encore dit),
  `non_applicable`, `contradictoire` (≥ 2 alternatives, aucune choisie), `a_confirmer` ;
- `confiance`, `extrait` (mots exacts), `justificatif`, `alternatives`, `corrections` (`de`, `vers`,
  `auteur` locuteur / système, `raison`, `change_sens`).

Contraintes conditionnelles dans le schéma : `inconnu` / `non_renseigne` / `non_applicable` imposent une
valeur nulle, `contradictoire` impose au moins deux alternatives. La correspondance `provenance` →
`origine_donnee` ADEME est fournie par la nomenclature `immo:n:terrain.provenance`.

Le schéma de relevé n'impose **aucune structure de logiciel métier** : il décrit ce qui est dit et vu sur
le terrain ; la colonne `ademe` du dictionnaire indique la correspondance vers le modèle officiel (notes sur
les écarts : surfaces unitaires vs totales, cm vs m).

## 5. Chaîne de traitement visée (côté application)

```
audio ──ASR (+ hotwords)──▶ transcription
      ──normalize()──▶ texte normalisé, quantités (unité seulement si dite), marqueurs (correction, doute)
      ──LexiconMatcher──▶ termes, concepts, alertes de confusion, homographes
      ──select_context()──▶ noyau + alertes + termes + fiches (≤ budget)
      ──LLM local (extraction)──▶ relevé JSON (valeurs enveloppées)
      ──validate_releve()──▶ signalements + questions
      ──▶ interface : questions au diagnostiqueur, jamais de correction silencieuse
```

Les étapes déterministes (normalisation, lexique, règles) ne dépendent d'aucun modèle ; le modèle n'est
sollicité que pour l'extraction structurée.

## 6. Distributions

`tools/build/build_pack.py` produit, de façon déterministe :

- `build/full/` : tout le pack en un JSON (`pack_complet.json`), schéma de relevé, hotwords, noyau ;
- `build/compact/` : version embarquée (< 200 Ko) — lexique du noyau, concepts nécessaires, règles
  compilées, résumés de fiches, dictionnaire de champs, tables pré-calculées, hotwords, noyau ;
- `build/MANIFEST.json` : tailles, SHA-256, estimation de jetons, contrôle des budgets.

Voir `docs/optimisation_embarquee.md` et `docs/contrat_integration.md`.
