# Contrat d'intégration (générique)

Ce contrat décrit **ce que le pack fournit** et **ce qu'un composant consommateur peut en attendre**. Il ne
suppose rien de l'implémentation d'Embedded AI Mk1 (dépôt non modifié, interfaces non présupposées) ni d'un
logiciel métier. Toutes les interfaces sont des fichiers (JSON, texte, Markdown) et, en option, une
bibliothèque Python de référence (`tools/kp/`) que l'on peut réimplémenter.

## 1. Garanties générales

| Garantie | Comment elle est vérifiée |
|---|---|
| Fonctionnement hors ligne, sans dépendance à un modèle | aucun appel réseau dans `tools/kp/` ; aucun modèle requis |
| Sorties déterministes et versionnées | `build/MANIFEST.json` (SHA-256 de chaque fichier) ; `build_pack.py --check` |
| Identifiants stables | motif `^[a-z][a-z0-9]*:[a-z]+:[a-z0-9_.-]+$` ; un identifiant publié n'est jamais réaffecté (voir maintenance) |
| Traçabilité | chaque concept, terme, règle et fiche cite `sources[{id, ref}]` présentes dans le registre |
| Aucune correction silencieuse | les règles signalent ; le normaliseur n'ajoute jamais d'unité non dite ; une confusion n'est jamais remplacée |
| Séparation réel / synthétique | variantes et cas portent `origine` ; `observe_terrain` réservé au niveau C |

Version de contrat : celle du pack (`meta.version` de `build/compact/meta.json`). Changement incompatible =
version majeure (voir `docs/maintenance.md`).

## 2. Points d'intégration

### 2.1 Reconnaissance vocale (ASR)

| Entrée fournie | Fichier |
|---|---|
| Mots favorisés (biais de vocabulaire, *hotwords*, *contextual biasing*) | `build/compact/hotwords.txt` (un par ligne, UTF-8) |
| Formes connues d'erreurs de transcription (pour post-traitement) | `build/compact/lexique.json` → `confusions[]` (`forme`, `cible`, `risque`, `change_sens`) |

Le pack ne contient **aucun** modèle acoustique. Les formes de confusion sont des hypothèses synthétiques
(`origine: synthetique_test`) tant que le cabinet n'a pas fourni de dictées réelles.

### 2.2 Normalisation et contextualisation

Référence : `tools/kp/normalize.py`.

```python
normalize(texte) -> {"texte": str,                  # nombres en chiffres, hésitations retirées
                     "quantites": [{valeur, unite|None, extrait, statut?}],
                     "dimensions": [{a, b, unite|None, extrait}],
                     "marqueurs": {"correction": [...], "doute": [...]}}
LexiconMatcher.from_terms(termes).match(texte) -> [Match]
# Match : debut, fin, forme, terme, concept, type (terme|synonyme|abreviation|orthographe|orale|confusion),
#         origine, cible?, change_sens?, risque?, alertes[], ambigu
```

Règles d'appariement : plus long motif d'abord ; sigles avec majuscule sensibles à la casse ; pluriel
simple toléré ; `-` et `/` équivalents à une espace ; à longueur égale une forme exacte l'emporte sur une
confusion, qui devient une alerte.

### 2.3 Sélection de contexte pour un modèle de langage

```python
select_context(texte, Retriever.from_pack(pack), budget=1200, core=noyau, k_kb=3)
  -> {"jetons_estimes", "budget", "parties": [{type: noyau|alertes|termes|kb|regle, texte}], "texte"}
```

Ordre de priorité sous budget : noyau d'instructions, alertes de confusion / homographes, termes reconnus
(définition courte), résumés de fiches (BM25 + concepts), titres des contrôles applicables. Les jetons sont
**estimés** (caractères / 3,5) : l'intégrateur calibre avec le tokeniseur réel.

### 2.4 Extraction structurée

Le modèle (ou tout autre extracteur) produit un **relevé** conforme à
`build/full/releve_logement.schema.json` (`$id urn:kp:immobilier:releve_logement`) :

```json
{"meta": {"id": "...", "date_visite": "2026-11-20", "origine": "reel_anonymise|synthetique_test"},
 "bien": {"id": "bien", "surface_habitable": {"valeur": 92, "unite": "m2", "statut": "renseigne",
          "provenance": "mesure", "canal": "dicte", "extrait": "quatre-vingt-douze mètres carrés"}},
 "parois": [{"id": "m1", "type": {"valeur": "immo:c:mur", "statut": "renseigne"}, "...": "..."}]}
```

Valeurs de concepts = identifiants `immo:c:*` ; valeurs codées = codes des nomenclatures indiquées dans
le dictionnaire ; références entre objets = `id`. Le dictionnaire lisible est `docs/generated/dictionnaire_donnees.md`.

### 2.5 Validation

```python
validate_releve(releve, pack, fin_releve=True|False) -> [signalement]
```

Format du signalement et sémantique des niveaux : `docs/regles.md` § 2 et § 6. `fin_releve=False`
pendant la dictée (pas de contrôle de complétude), `True` à la clôture.

Implémentation non Python : charger `build/compact/regles.json` (expressions), `champs.json`,
`concepts.json`, `tables.json` et implémenter le langage décrit dans `docs/regles.md` § 4 (sous-ensemble
d'expressions, ~30 fonctions). Les jeux d'essai de `build/full/pack_complet.json` (`regles.*.tests`)
servent de tests de conformité de la réimplémentation.

### 2.6 Recherche documentaire

`build/compact/kb.json` (résumés, concepts, mots-clés, sources) ou `build/full/pack_complet.json` → `kb`
(corps complet). Référence : `Retriever.search(requete, k)` (BM25 k1 = 1,2, b = 0,75, bonus 1,5 par concept
partagé). Index reconstruit au chargement (39 fiches : ~0,1 s).

### 2.7 Application locale et application mobile

| Besoin | Fichiers | Taille |
|---|---|---|
| Embarqué minimal (mobile) | `build/compact/*` | < 200 Ko au total |
| Poste local complet | `build/full/*` | < 1 Mo |
| Données officielles complètes (nomenclatures 10.1.0) | `build/full/pack_complet.json` → `nomenclatures` | inclus |

L'application est responsable de l'interface (questions au diagnostiqueur), du stockage du relevé et de
l'anonymisation. Le pack ne contient ni adresse ni donnée personnelle et le schéma de relevé n'a pas de
champ d'adresse (seul le département est prévu).

## 3. Mesure de l'apport du pack pour un modèle donné

```bash
python3 tools/kp/evaluate.py prompts --mode sans --jeu test > sans.jsonl
python3 tools/kp/evaluate.py prompts --mode avec --jeu test > avec.jsonl
# … faire répondre le modèle : une ligne {"id": ..., "releve": {...}} par cas …
python3 tools/kp/evaluate.py score predictions_sans.jsonl --jeu test
python3 tools/kp/evaluate.py score predictions_avec.jsonl --jeu test
```

Indicateurs : exactitude des valeurs (unités converties) et des statuts, inventions, signalements obtenus.
`--bruite` utilise les transcriptions bruitées.

## 4. Extensions (niveau C)

`apply_extension(pack, dossier)` superpose une extension ; règles dans `extensions/_template/README.md`.
Une application peut charger `build/` puis appliquer l'extension du cabinet au démarrage.

## 5. Hors contrat

Calcul 3CL, étiquette, rapport réglementaire, structure Liciel, envoi à l'observatoire ADEME, conseil juridique.
