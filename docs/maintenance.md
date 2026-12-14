# Maintenance et mise à jour

## 1. Versionnement

Version du pack : `packs/immobilier/pack.yaml` → `version` (semver).

| Changement | Version | Exemples |
|---|---|---|
| Correctif sans effet sur les identifiants ni les formats | PATCH | coquille, page source corrigée, nouvelle variante |
| Ajout compatible | MINOR | nouveau terme, nouvelle règle, nouvelle fiche, nouveau champ facultatif |
| Changement incompatible | MAJOR | champ renommé ou supprimé, identifiant retiré, changement de sémantique d'un statut |

Règles sur les identifiants :
- un identifiant publié n'est **jamais réaffecté** à une autre notion ;
- un élément obsolète reste présent avec `validation: obsolete` (règles, termes) ou `remplace` (fiches),
  pendant au moins une version mineure ;
- `date_gel_connaissances` est mise à jour à chaque revue des sources.

## 2. Procédure de mise à jour

```bash
# 1. moissonner à nouveau (réseau requis)
git clone https://gitlab.com/observatoire-dpe/observatoire-dpe.git /tmp/observatoire-dpe
python3 tools/harvest/harvest_ademe_observatoire.py /tmp/observatoire-dpe   # lit le clone, n'exécute aucun code du dépôt
python3 tools/harvest/harvest_web_sources.py              # documents listés dans sources/harvest_web.yaml
# 2. régénérer les nomenclatures officielles
python3 tools/build/extract_official_nomenclatures.py
# 3. modifier le pack (lexique, règles, fiches…) puis régénérer
python3 tools/build/build_schemas.py
python3 tools/build/build_pack.py
python3 tools/build/build_reports.py
# 4. contrôler
python3 tools/kp/validate.py
python3 -m pytest tests
python3 tools/kp/evaluate.py pack --jeu test --resume
```

Le validateur échoue si un fichier généré n'est pas à jour : aucun livrable ne peut diverger de ses sources.

## 3. Changements réglementaires connus à surveiller

| Échéance | Changement | Impact sur le pack | Source |
|---|---|---|---|
| 2027-01-01 | DPE 2.7 / audit 2.6 deviennent obligatoires (fin du DPE 2.6 au 31/12/2026) | nomenclatures déjà extraites du modèle 10.1.0 (DPE 2.7) ; vérifier le CHANGELOG ADEME et les contrôles de cohérence à chaque nouvelle version | `src:ademe-observatoire-dpe` (CHANGELOG, versions.yml) |
| 2027-01-01 | Facteur de conversion électricité 1,9 → 1,7 | aucun (le pack ne calcule pas) ; fiche `immo:kb:facteur_conversion_electricite` | `src:mte-faq-pef-electricite` |
| 2028-01-01 | Audit outre-mer étendu à la classe E | fiche `immo:kb:audit_energetique` | `src:sp-f37110-audit-energetique` |
| 2034-01-01 | Audit étendu à la classe D | idem | idem |

À chaque nouvelle version du modèle ADEME :
1. relancer la moisson et l'extraction ;
2. comparer les tables (`git diff packs/immobilier/nomenclatures/officielles/`) : un code supprimé ou
   renuméroté casse les sélecteurs (le validateur signale les sélecteurs vides) ;
3. relire les contrôles de cohérence modifiés (`controle_coherence.py`, lecture seule) et mettre à jour les
   règles transposées et la fiche `immo:kb:controles_coherence_officiels` ;
4. mettre à jour `versions_reglementaires` du manifeste.

Ne jamais mélanger deux versions du modèle dans un même pack : les nomenclatures sont figées sur une version
(`10.1.0`) et le manifeste l'indique.

## 4. Ajouter des connaissances

| Élément | Fichier | Exigences |
|---|---|---|
| Concept | `ontology/<domaine>.yaml` | parent `est_un`, définition, source ; correspondance ADEME par sélecteur si elle existe |
| Terme | `lexicon/<domaine>.yaml` | concept existant ; chaque variante avec `origine` honnête ; `hotword` seulement pour le vocabulaire fréquent |
| Règle | `rules/<domaine>.yaml` | voir `docs/regles.md` § 7 |
| Fiche | `kb/<thème>/<slug>.md` | en-tête conforme ; « Ce que dit la source » distinct de l'interprétation ; page précise |
| Source | `sources/registry.yaml` | `statut_consultation` exact ; une connaissance n'est attribuée qu'à une source `consulte` |
| Cas de test | `corpus/dev` (mise au point) ou `corpus/test` (gelé) | `origine: synthetique_test` ; justification ; ne pas modifier `test` pour améliorer un score |

Origine des variantes : `source_officielle` (lue dans une source consultée), `usage_professionnel_non_source`
(usage courant connu, non vérifié), `synthetique_test` (forme imaginée pour les tests),
`observe_terrain` (uniquement niveau C, relevée dans des données réelles du cabinet).

## 5. Corpus de test : discipline

- Le jeu `test` ne sert qu'à mesurer. Toute correction d'un cas `test` après exécution est consignée dans
  `reports/evaluation_corpus.md` (avant / après, raison) ; les résultats de la première exécution sont
  conservés (`reports/evaluation/test_premiere_execution.json`).
- Le validateur refuse un recouvrement de 6-grammes entre `test` et le reste du pack.
- Renouveler périodiquement le jeu `test` (nouveaux cas rédigés sans regarder les échecs précédents).

## 6. Sources inaccessibles

Légifrance est protégé contre les robots : les articles du CCH et les décrets sont enregistrés
`inaccessible` et ne sont cités qu'à travers les sources consultées qui les reprennent. Ne pas contourner les
protections anti-robots ; consulter manuellement si nécessaire et mettre le registre à jour.
