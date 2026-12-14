# Optimisation pour l'exécution embarquée (petits modèles locaux)

## 1. Principe : le moins possible dans la fenêtre du modèle

| Étage | Outil | Dans le contexte du modèle ? |
|---|---|---|
| Normalisation (nombres, unités, hésitations, marqueurs) | `normalize()` | non (prétraitement) |
| Reconnaissance des termes, alertes de confusion | `LexiconMatcher` | seulement les termes reconnus |
| Contrôles de cohérence | `validate_releve()` | non (post-traitement) |
| Connaissances de fond | `select_context()` | 3 résumés de fiches au plus |
| Instructions | `prompts/noyau.md` | toujours (≈ 490 jetons) |

Les règles déterministes **ne passent jamais par le modèle** : 52 règles + contrôles automatiques
s'exécutent en quelques millisecondes et ne consomment aucun jeton.

## 2. Noyau et connaissances étendues

| Niveau | Contenu | Distribution |
|---|---|---|
| `noyau` | 155 termes, fiches essentielles, hotwords | `build/compact` |
| `etendu` | 101 termes, fiches complémentaires (résumé) | `build/compact` (fiches) / `build/full` (termes) |
| `documentaire` | 22 termes, fiches de contexte réglementaire | `build/full` |

## 3. Budgets et mesures

Budgets fixés en début de mission, contrôlés à chaque build (`build/MANIFEST.json`) :

| Budget | Valeur max | Mesuré |
|---|---|---|
| Distribution compacte | 1 000 000 octets | ≈ 173 000 octets |
| Noyau d'instructions | 700 jetons estimés | ≈ 493 |
| Contexte dynamique | 1 200 jetons estimés | borné par construction ; contextes générés pour les 28 cas du corpus : ≤ 1 094 |

Mesures de temps (Python 3.13, 1 cœur d'un Xeon 2,1 GHz, pack source chargé) :

| Opération | Durée moyenne |
|---|---|
| Chargement du pack source (YAML) | 0,8 s (une fois) |
| Construction des index (lexique, BM25) | 0,1 s (une fois) |
| Normalisation d'une phrase | 0,2 ms |
| Appariement lexical d'une phrase | 2 ms |
| Recherche BM25 (top 3) | 2 ms |
| Sélection de contexte complète | 4 ms |
| Validation d'un relevé complet (exemple synthétique) | 8 ms |
| Mémoire résidente maximale du processus | 24 Mo |

Ces mesures portent sur l'implémentation Python de référence ; une réimplémentation native sur mobile
devrait être au moins aussi rapide. Le chargement depuis `build/compact/*.json` évite l'analyse YAML.

## 4. Estimation des jetons

`estimate_tokens = ceil(caractères / 3,5)` — approximation pour le français. Les tokeniseurs réels varient
(les identifiants `immo:c:…` et les accents coûtent plus cher). À calibrer : mesurer le rapport réel sur
`build/compact/noyau.md` avec le tokeniseur du modèle retenu, puis ajuster `budget`.

## 5. Recommandations d'intégration

1. **Ne pas envoyer les identifiants complets** au modèle si la fenêtre est très courte : demander des
   libellés et convertir en identifiants par le lexique (appariement exact) après génération.
2. **Sortie contrainte** : si le moteur d'inférence le permet (grammaire JSON / GBNF), contraindre la sortie
   au schéma du relevé ou à un sous-schéma par collection.
3. **Découper la dictée** par élément (une paroi, une baie…) : contexte plus court, erreurs de rattachement
   réduites.
4. **Valider après chaque élément** avec `fin_releve=False`, puis une fois en fin de relevé avec `True`.
5. **Questions plutôt que corrections** : afficher le champ `question` des signalements.
6. Mettre en cache les index (lexique, BM25) au démarrage de l'application.

## 6. Limites

- Les mesures de qualité disponibles portent sur les composants déterministes et le corpus synthétique
  (`reports/evaluation_corpus.md`). Aucun modèle de langage n'a été évalué dans cette mission (pas de
  modèle exécuté) : le banc `tools/kp/evaluate.py` est prêt pour le faire.
- Les variantes orales et confusions sont synthétiques ; leur couverture des erreurs ASR réelles est
  inconnue.
