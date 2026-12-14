# Knowledge Pack Immobilier Mk1

Paquet de connaissances structuré, versionné et utilisable **hors ligne** pour le diagnostic immobilier
français — périmètre initial : **relevé DPE d'un logement existant**. Il sert à reconnaître, contextualiser,
structurer et contrôler les dictées d'un diagnostiqueur. Il ne dépend d'aucun modèle d'IA ni d'aucun
logiciel métier, et **ne calcule pas le DPE**.

> Phase I (acquisition et structuration des connaissances) — version 0.1.0, connaissances gelées au
> 2026-12-14. Aucune donnée réelle ; aucune validation par un diagnostiqueur certifié à ce stade.

## Contenu

| Module | Emplacement | Volume |
|---|---|---|
| Schémas génériques (niveau A) | `core/schemas/` | 11 schémas JSON |
| Registre des sources | `packs/immobilier/sources/` | 34 sources (31 consultées), SHA-256 des copies |
| Ontologie | `packs/immobilier/ontology/` | 375 concepts, 22 relations |
| Nomenclatures | `packs/immobilier/nomenclatures/` | 47 tables officielles ADEME (modèle 10.1.0) + 8 de terrain |
| Lexique | `packs/immobilier/lexicon/` | 278 termes, variantes typées par origine, 71 mots favorisés ASR |
| Schéma de relevé | `packs/immobilier/schemas/` | 14 collections, 111 champs, valeurs enveloppées (provenance, statut, corrections) |
| Règles de validation | `packs/immobilier/rules/` | 52 règles testées + contrôles automatiques |
| Base documentaire | `packs/immobilier/kb/` | 39 fiches sourcées |
| Corpus de test | `packs/immobilier/corpus/` | 28 dictées synthétiques (dev / test) |
| Version complète / compacte | `build/full/`, `build/compact/` | < 1 Mo / < 200 Ko |
| Extension cabinet (niveau C) | `extensions/_template/` | mécanisme seulement |
| Outils | `tools/kp/`, `tools/build/`, `tools/harvest/` | Python ≥ 3.10, PyYAML, jsonschema |

## Démarrage

```bash
pip install -r requirements.txt
```

```bash
python3 tools/kp/validate.py
```

```bash
python3 -m pytest tests
```

```bash
python3 tools/kp/evaluate.py pack --jeu test --resume
```

Exemple d'utilisation (Python) :

```python
import sys; sys.path.insert(0, "tools")
from kp.pack import load_pack
from kp.normalize import normalize
from kp.retrieve import Retriever, select_context
from kp.rules import validate_releve

pack = load_pack()
texte = normalize("Mur nord en parpaing de vingt, euh, isolé par l'intérieur")["texte"]
retr = Retriever.from_pack(pack)
print(select_context(texte, retr, budget=800)["texte"])      # contexte pour un petit modèle
# … extraction d'un relevé JSON par le modèle …
# signalements = validate_releve(releve, pack, fin_releve=False)
```

## Principes

- **Une connaissance = une source consultée** (ou la pseudo-source `src:redaction-kp`, signalée comme non vérifiée).
- **Signaler, jamais corriger** : unités non dites, confusions, contradictions et corrections sont tracées et
  donnent lieu à des questions.
- **Réel ≠ synthétique** : chaque variante et chaque cas porte son origine ; `observe_terrain` est réservé
  aux données réelles du cabinet.
- **Mesuré, pas affirmé** : rapports de couverture et de validation générés par les outils.

## Documentation

| Document | Sujet |
|---|---|
| `docs/00_analyse_critique_specification.md` | critique de la spécification, choix d'architecture, réévaluation après ouverture du réseau |
| `docs/architecture.md` | niveaux A / B / C, modules, valeur enveloppée, chaîne de traitement |
| `docs/contrat_integration.md` | contrat générique : ASR, contextualisation, extraction, validation, recherche, applications |
| `docs/regles.md` | format et langage des règles (portable) |
| `docs/optimisation_embarquee.md` | budgets, mesures, recommandations pour petits modèles |
| `docs/maintenance.md` | versionnement, mise à jour, échéances réglementaires |
| `docs/guide_collecte_beuneche.md` | collecte de données réelles auprès du cabinet (niveau C) |
| `docs/generated/dictionnaire_donnees.md` | dictionnaire du relevé (généré) |
| `reports/synthese.md` | synthèse de la mission |
| `reports/couverture.md` | couverture (généré) |
| `reports/validations_effectuees.md` | validations réalisées et non réalisées |
| `reports/evaluation_corpus.md` | évaluation sur le corpus synthétique |
| `reports/incertitudes.md` | hypothèses, écarts entre sources, sources inaccessibles |

## Hors périmètre

Produit commercial, entraînement de modèle, intégration Liciel, calcul 3CL / étiquette, rapport
réglementaire, assistant juridique, données clients réelles, validation professionnelle finale.

## Licences

Contenus tiers sous Licence Ouverte / Etalab 2.0 (ADEME, ministère de la Transition écologique) :
attribution dans `packs/immobilier/sources/registry.yaml` et `packs/immobilier/harvest/*/`. Les pages
Service-Public ne sont pas redistribuées (empreinte seulement ; contenu paraphrasé et cité). Licence du
contenu original : à définir par le propriétaire du dépôt.
