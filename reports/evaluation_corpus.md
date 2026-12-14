# Évaluation sur le corpus synthétique

> Corpus : 28 cas **synthétiques** (14 dev, 14 test), rédigés pour la mission ; aucune dictée réelle.
> Outil : `python3 tools/kp/evaluate.py pack --jeu dev|test`. Résultats bruts : `reports/evaluation/*.json`.

## 1. Ce qui est mesuré

Sans modèle de langage (composants déterministes du pack) :

1. **Reconnaissance des termes attendus** dans la dictée propre et dans la transcription bruitée, après
   normalisation, par l'appariement lexical :
   - avec le lexique complet (synonymes, abréviations, variantes) ;
   - avec les **seuls termes canoniques** (ablation : apport des variantes du lexique).
   Une forme de confusion repérée (ex. « vélo » pour « Velux ») n'est **pas** comptée comme reconnue :
   elle produit une alerte, ce qui est le comportement voulu.
2. **Signalements** produits par les règles sur le relevé attendu : précision, rappel, et signalements
   interdits (`non_signalements`) présents.
3. **Conformité** des relevés attendus au schéma JSON.

Non mesuré : la précision des termes (les listes attendues ne sont pas exhaustives) et la qualité d'un
modèle de langage (aucun modèle exécuté ; protocole prêt : `docs/contrat_integration.md` § 3).

## 2. Résultats

| Mesure | dev (mise au point) | test — 1re exécution | test — après corrections de l'attendu |
|---|---|---|---|
| Termes, dictée propre, lexique complet (rappel) | 44/44 = 1,000 | 43/44 = 0,977 | 43/44 = 0,977 |
| Termes, transcription bruitée, lexique complet | 44/44 = 1,000 | 41/44 = 0,932 | 41/44 = 0,932 |
| Termes, dictée propre, termes canoniques seuls | 29/44 = 0,659 | 35/44 = 0,795 | 35/44 = 0,795 |
| Termes, transcription bruitée, termes canoniques seuls | 27/44 = 0,614 | 33/44 = 0,750 | 33/44 = 0,750 |
| Signalements : précision | 1,000 | 0,867 | 1,000 |
| Signalements : rappel | 1,000 | 0,867 | 1,000 |
| Signalements interdits présents | 0 | 0 | 0 |
| Relevés attendus non conformes au schéma | 0 | 0 | 0 |

Lecture :
- Le jeu **dev** a servi à corriger l'outillage et le lexique : son score parfait n'est pas une mesure de
  généralisation.
- Sur le jeu **test**, les variantes du lexique apportent environ +18 points de rappel sur la dictée propre
  et sur la transcription bruitée par rapport aux seuls termes canoniques.
- Les 3 échecs restants sur la transcription bruitée sont, pour deux d'entre eux, des erreurs ASR
  correctement **signalées** comme confusions (« à lu » pour « alu », « vélo » pour « Velux ») et non
  corrigées en silence ; le troisième (« le propriétaire dit ») est une vraie lacune du lexique,
  **volontairement non corrigée** pour ne pas ajuster le lexique sur le jeu test.

## 3. Corrections apportées après la première exécution du jeu test

La première exécution est conservée telle quelle : `reports/evaluation/test_premiere_execution.json`.

| Cas | Constat | Nature | Correction |
|---|---|---|---|
| test_003 | `menuiserie_metal_rupture_non_precisee` non déclenchée | **erreur de l'attendu** : la valeur dictée n'avait ni `canal: dicte` ni `extrait`, que la règle exige à juste titre | attendu complété (`canal`, `extrait: "alu"`) |
| test_004 | `auto.plage_plausible` en plus | **erreur de l'attendu** : 1925 est hors de la plage plausible des années d'installation (signal légitime oublié) | signal ajouté à l'attendu |
| test_005 | `pac_air_air_sans_refroidissement` non déclenchée | **erreur de l'attendu** : contrôle de fin de relevé évalué sur un fragment | cas marqué `fin_releve: true` ; installation individuelle déduite ajoutée |
| test_007 | `auto.domaine` en plus | **lacune du pack** : un radiateur électrique (effet Joule) ne pouvait pas porter de surface chauffée | dictionnaire de champs : `emetteurs.type` accepte les appareils à effet Joule (note ajoutée) |
| test_014 | « le propriétaire dit » non reconnu | lacune du lexique | **non corrigée** (pas d'ajustement sur le jeu test) |

Avant la première exécution du jeu test, l'exécution du jeu dev avait conduit à corriger l'appariement
lexical (sensibilité à la casse des mots de 3 lettres, pluriels, « / » et « - », priorité des formes exactes
sur les confusions, confusions sur mots outils) et deux attendus erronés du jeu dev.

## 4. Limites

- Corpus petit (28 cas) et rédigé par le même auteur que le pack : biais favorable probable.
- Transcriptions bruitées **simulées** : elles ne reproduisent pas les erreurs d'un moteur ASR réel.
- Un jeu de test de dictées réelles anonymisées (niveau C, privé) est indispensable pour une mesure
  représentative (voir `docs/guide_collecte_beuneche.md`).
