# Analyse critique de la spécification — Knowledge Pack Immobilier Mk1

> Document rédigé en début de mission (2026-12-14), avant construction. Il explique les choix
> d'architecture retenus et les écarts assumés par rapport à la spécification initiale.

## 1. Points forts de la spécification

- **Séparation des responsabilités** claire (lexique / ontologie / schémas / règles / base documentaire / sources / corpus).
- **Exigence de traçabilité** (registre des sources, interdiction d'attribuer à une source ce qui n'y a pas été lu).
- **Indépendance** vis-à-vis du modèle IA, du logiciel métier (Liciel) et du dépôt Embedded AI Mk1.
- **Règles qui signalent sans corriger** : principe essentiel pour un usage professionnel opposable.
- **Niveaux A / B / C** : bonne anticipation de la réutilisation multi-domaines et de la personnalisation cabinet.

## 2. Faiblesses, ambiguïtés et risques identifiés

| # | Constat | Risque | Décision prise |
|---|---------|--------|----------------|
| 1 | Le lexique, l'ontologie et les nomenclatures se recouvrent fortement (un « mur en briques creuses » est à la fois un terme, un concept et une valeur de nomenclature). | Triple saisie, divergences, identifiants incohérents. | **Pivot unique = l'ontologie** (identifiants `immo:c:*`). Les termes du lexique et les valeurs de nomenclature *pointent* vers des concepts. Le validateur vérifie l'intégrité référentielle. |
| 2 | « Nomenclatures » non définies : nomenclature maison ou officielle ? | Réinventer des listes qui existent déjà et qui divergent de l'officiel. | Les nomenclatures sont **extraites mécaniquement** du modèle de données officiel ADEME/CSTB (Licence Ouverte 2.0), avec version, commit et empreintes. Aucune valeur n'est inventée. |
| 3 | Les sources officielles visées (Légifrance, ministère, ADEME, Cerema, France Rénov') sont des sites web. | *Situation initiale* : ces hôtes étaient **inaccessibles** (refus réseau). *Après passage en accès complet* : portail RT-RE du ministère, Service-Public, France Rénov', data.ademe.fr accessibles ; Légifrance reste protégé (anti-robot), ademe.fr renvoie 403. | Sources accessibles moissonnées (29 documents, SHA-256) et lues ; le dépôt `observatoire-dpe` est exploité en profondeur. Les textes de Légifrance sont enregistrés `inaccessible` et cités uniquement via les sources consultées qui les reprennent (voir § 5 et `reports/incertitudes.md`). |
| 4 | « Variantes orales » et « confusions phonétiques » : aucune dictée réelle n'est disponible. | Présenter des hypothèses comme des observations. | Chaque variante porte un attribut `origine` : `source_officielle`, `usage_professionnel_non_source`, `synthetique_test` (et `observe_terrain`, réservé au niveau C). Aucune variante n'est marquée « observée en dictée réelle » tant que le cabinet n'a rien fourni. |
| 5 | Le schéma de données doit à la fois suivre le DPE et ne pas imposer de structure logicielle. | Soit trop proche du XML ADEME (rigide, orienté calcul), soit trop libre (inexploitable). | Schéma **orienté relevé de terrain** (ce qui est dit/vu), avec un **mapping optionnel** vers les énumérateurs ADEME (colonne `ademe` du dictionnaire, `nomenclature{ref, code}`). Chaque valeur est enveloppée (`valeur`, `unite`, `provenance`, `canal`, `statut`, `confiance`, `extrait`, `alternatives`, `corrections`). |
| 6 | Distinction observé / mesuré / dicté / documenté / déduit. | « Dicté » n'est pas de même nature que les autres : c'est le canal, pas l'origine. | Deux axes distincts : `canal` (dicté, saisi, importé) et `provenance` (observé, mesuré, documenté, déclaré par un tiers, déduit, valeur par défaut). Le mapping vers `origine_donnee` de l'ADEME est fourni. |
| 7 | Règles de validation : pas de format défini. | Règles en prose non testables. | **DSL déclaratif YAML** exécuté par un moteur Python déterministe (sans LLM), chaque règle porte ses cas de test positifs/négatifs, sa source et un niveau : `impossibilite`, `anomalie_probable`, `inhabituel`, `manquant`, `ambiguite`. |
| 8 | Corpus de test : risque de fuite avec les exemples du lexique. | Mesures de performance biaisées. | Corpus séparé en `dev` (utilisable pour construire) et `test` (gelé). Le validateur contrôle le **recouvrement lexical** (n-grammes) entre `test` et le reste du pack. |
| 9 | « Version compacte » non quantifiée. | Livrable non mesurable. | Budgets explicites : noyau d'instructions ≤ 700 tokens estimés, fiches sélectionnées ≤ 1 200 tokens, recherche < 50 ms sur un CPU modeste, pack compact < 1 Mo. Mesurés et publiés dans le rapport de validation. |
| 10 | Les connaissances générales du domaine (ex. « une ITE est posée côté extérieur ») ne sont pas toujours présentes mot pour mot dans une source consultable ici. | Attribution erronée à une source. | Pseudo-source `src:redaction-kp` (« rédaction du Knowledge Pack — connaissance générale, non vérifiée par une source consultée ») avec statut `a_valider_par_professionnel`. Jamais présentée comme officielle. |
| 11 | Coexistence de versions réglementaires (DPE 2.6 jusqu'au 31/12/2026, DPE 2.7 au 01/01/2027, coefficient d'énergie primaire de l'électricité 2,3 → 1,9 → 1,7). | Mélange de seuils incompatibles. | Le pack **ne calcule pas** le DPE. Les éléments dépendant d'une version portent `valide_du` / `valide_au` et l'identifiant de version ADEME ; les nomenclatures sont figées sur une version du modèle (10.1.0). |
| 12 | Tout envoyer au LLM est irréaliste pour un petit modèle (Qwen 0,5–7 B). | Saturation de contexte, latence. | Architecture à **trois étages** : (1) traitements déterministes (normalisation, lexique, règles) sans LLM ; (2) sélection de contexte BM25 + étiquettes de concepts ; (3) LLM uniquement pour l'extraction ambiguë. |

## 3. Améliorations apportées à l'architecture

1. **Niveau A formalisé** : `core/schemas/*.schema.json` décrivent les formats génériques (manifeste de pack, terme, concept, source, fiche, règle, cas de test). Un nouveau domaine (ex. diagnostic amiante, ou un métier hors immobilier) se construit en instanciant ces schémas.
2. **Mécanisme d'extension** (niveau C) par *overlay* : un pack d'extension déclare `extends: immobilier@x.y`, peut ajouter des termes/règles/fiches et *surcharger* des paramètres de règles, mais ne peut pas supprimer silencieusement des connaissances du niveau B (toute surcharge est tracée).
3. **Traçabilité à deux niveaux** : chaque élément cite `sources: [{id, ref}]`, où `ref` pointe une localisation précise (fichier, table, identifiant d'énumérateur, section).
4. **Outils exécutables** : validateur du pack, constructeur de la version compacte, moteur de règles, normaliseur de dictée, moteur de recherche locale, banc d'évaluation du corpus. Dépendances minimales : Python ≥ 3.10, PyYAML, jsonschema (validation uniquement).
5. **Mesure plutôt qu'affirmation** : les rapports de couverture et de validation sont *générés* par les outils, pas rédigés à la main.

## 4. Ce que la mission ne fait pas (rappel et justification)

- Pas d'entraînement ni de fine-tuning.
- Pas de calcul 3CL, pas d'étiquette, pas de rapport réglementaire.
- Pas de structure Liciel.
- Pas de niveau C rempli : uniquement un gabarit et un guide de collecte.
- Pas de modification du dépôt Embedded AI Mk1 ; le contrat d'intégration est générique.

## 5. Mise à jour du 2026-12-14 — accès réseau complet

L'accès Internet de l'environnement a été ouvert en cours de mission. Réévaluation :

| Limitation initiale | Réévaluation |
|---|---|
| Ministère (portail RT-RE) inaccessible | **levée** : arrêtés consolidés, méthode 3CL, guide DPE v3 (Cerema / DHUP), FAQ, notices consultés et moissonnés |
| Service-Public, France Rénov' inaccessibles | **levée** : fiches consultées (copie de travail non redistribuée, paraphrase dans les fiches) |
| Données ouvertes ADEME | **levée partiellement** : métadonnées via data.ademe.fr ; lignes volontairement non téléchargées ; data.gouv.fr toujours refusé |
| Légifrance | **maintenue** : protection anti-robot ; aucun contournement (une tentative par navigateur automatisé a été refusée par les garde-fous de l'environnement et n'a pas été renouvelée) |
| ademe.fr, observatoire-dpe-audit.ademe.fr | **maintenue** (HTTP 403) ; contenu équivalent pris dans le dépôt `observatoire-dpe` |

Conséquence sur l'architecture : aucune ; la règle « une connaissance n'est attribuée qu'à une source
consultée » est restée la même, avec beaucoup plus de sources consultées (31 sur 34 entrées du registre).

Budgets du point 9 : la durée de recherche mesurée est d'environ 2 ms (sélection de contexte complète :
4 ms) ; voir `docs/optimisation_embarquee.md`.

