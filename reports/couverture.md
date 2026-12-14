# Rapport de couverture — Knowledge Pack Immobilier

> Généré par `tools/build/build_reports.py` à partir du pack version 0.1.0 (gel des connaissances : 2026-12-14). Ne pas modifier à la main.

## 1. Sources

| Statut de consultation | Sources |
|---|---|
| consulte | 31 |
| inaccessible | 2 |
| reference_indirecte_non_consulte | 1 |

| Niveau d'autorité (1 = texte réglementaire … 5 = rédaction interne) | Sources |
|---|---|
| 4 | 19 |
| 1 | 7 |
| 3 | 5 |
| 2 | 2 |
| 5 | 1 |

Sources non consultées directement :

- `src:cch-r156-1` — Article R. 156-1 du CCH (définition de la surface habitable ; ancien R. 111-2) (inaccessible)
- `src:arrete-2026-08-19-pef-electricite` — Arrêté du 19 août 2026 modifiant le facteur de conversion de l'énergie finale en énergie primaire de l'électricité relatif au DPE (reference_indirecte_non_consulte)
- `src:decrets-2020-1609-1610` — Décrets n° 2020-1609 et n° 2020-1610 du 17 décembre 2020 (DPE et affichage ; durée de validité) (inaccessible)

## 2. Ontologie

- Concepts : **375** ; reliés à une nomenclature officielle ADEME : **206**.
- Types de relations : 22.

| Branche (sous `immo:c:entite`) | Concepts |
|---|---|
| immo:c:equipement | 90 |
| immo:c:materiau | 35 |
| immo:c:paroi | 26 |
| immo:c:espace_adjacent | 23 |
| immo:c:grandeur | 19 |
| immo:c:local | 17 |
| immo:c:unite | 16 |
| immo:c:energie | 15 |
| immo:c:diagnostic_immobilier | 12 |
| immo:c:isolation_thermique | 9 |
| immo:c:systeme_constructif | 9 |
| immo:c:mode_obtention_donnee | 7 |
| immo:c:orientation | 7 |
| immo:c:couverture | 6 |
| immo:c:fermeture | 6 |
| immo:c:menuiserie | 6 |
| immo:c:niveau | 6 |
| immo:c:pont_thermique | 6 |
| immo:c:vitrage | 5 |
| immo:c:type_pose | 4 |
| immo:c:usage_energetique | 4 |
| immo:c:batiment | 3 |
| immo:c:doublage | 3 |
| immo:c:logement | 3 |
| immo:c:masque | 3 |
| immo:c:reseau_distribution | 3 |

Plus 32 concepts isolés directement sous la racine.

## 3. Nomenclatures

- Tables officielles extraites (modèle ADEME 10.1.0) : **47** sur 84 tables d'énumération du dépôt moissonné.
- Tables officielles effectivement utilisées (dictionnaire de champs ou correspondances de concepts) : **40**.
- Nomenclatures de terrain du pack : **8** (annee_vers_periode, canal, confiance, niveau_signalement, provenance, secteur_orientation, statut_valeur, unites).

## 4. Schéma du relevé (dictionnaire de champs)

| Collection | Champs | Correspondance ADEME indiquée | Obligatoires (toujours ou selon contexte) |
|---|---|---|---|
| bien | 15 | 10 | 6 |
| pieces | 6 | 0 | 1 |
| parois | 19 | 12 | 8 |
| baies | 21 | 15 | 9 |
| portes | 6 | 4 | 3 |
| ponts_thermiques | 4 | 4 | 2 |
| generateurs_chauffage | 10 | 6 | 3 |
| emetteurs | 5 | 1 | 1 |
| generateurs_ecs | 8 | 5 | 5 |
| ventilations | 3 | 3 | 1 |
| climatisations | 3 | 3 | 1 |
| productions_enr | 6 | 4 | 3 |
| justificatifs | 3 | 1 | 1 |
| observations | 2 | 0 | 1 |

Total : **111** champs, dont **68** avec une correspondance indiquée vers le modèle ADEME (qui compte 765 variables, dont une grande partie de résultats de calcul hors périmètre).

## 5. Lexique

- Termes : **278** ; mots favorisés pour l'ASR (hotwords) : **71**.

| Niveau | Termes |
|---|---|
| noyau | 155 |
| etendu | 101 |
| documentaire | 22 |

| Catégorie | Termes |
|---|---|
| systeme | 72 |
| enveloppe | 63 |
| menuiserie | 39 |
| batiment | 25 |
| isolation | 25 |
| unite | 12 |
| grandeur | 11 |
| donnee | 9 |
| orientation | 9 |
| energie | 8 |
| diagnostic | 5 |

| Type de variante | Origine | Nombre |
|---|---|---|
| abreviations | source_officielle | 39 |
| abreviations | usage_professionnel_non_source | 51 |
| confusions | source_officielle | 1 |
| confusions | synthetique_test | 172 |
| confusions | usage_professionnel_non_source | 1 |
| synonymes | source_officielle | 87 |
| synonymes | synthetique_test | 26 |
| synonymes | usage_professionnel_non_source | 238 |
| variantes_orales | synthetique_test | 64 |
| variantes_orales | usage_professionnel_non_source | 2 |
| variantes_orthographiques | source_officielle | 1 |
| variantes_orthographiques | synthetique_test | 11 |
| variantes_orthographiques | usage_professionnel_non_source | 12 |

Aucune variante n'a l'origine `observe_terrain` : elle est réservée aux données réelles du cabinet (niveau C).

## 6. Règles de validation

- Règles déclaratives : **52**, toutes avec jeux d'essai positifs et négatifs exécutés par le validateur.
- Contrôles automatiques supplémentaires dérivés du dictionnaire (type, unité, plages physique et plausible, domaine des concepts, codes, références, champs requis, contradictions, corrections, provenance déclarée).

| Famille | Règles |
|---|---|
| coherence_technique | 15 |
| association_douteuse | 11 |
| contradiction | 7 |
| unite | 7 |
| manquant | 6 |
| ambiguite | 3 |
| provenance | 3 |

| Niveau de signalement | Règles |
|---|---|
| anomalie_probable | 27 |
| impossibilite | 9 |
| inhabituel | 7 |
| manquant | 6 |
| ambiguite | 3 |

| Statut de validation | Règles |
|---|---|
| a_valider_par_professionnel | 25 |
| verifie_source | 22 |
| hypothese | 5 |

| Portée | Règles |
|---|---|
| baies | 12 |
| parois | 12 |
| releve | 10 |
| generateurs_ecs | 5 |
| bien | 3 |
| generateurs_chauffage | 3 |
| productions_enr | 2 |
| emetteurs | 1 |
| justificatifs | 1 |
| ponts_thermiques | 1 |
| portes | 1 |
| ventilations | 1 |

## 7. Base documentaire

- Fiches : **39**.

| Thème | Fiches |
|---|---|
| enveloppe | 8 |
| systemes | 8 |
| cadre | 6 |
| donnees | 5 |
| menuiseries | 5 |
| terrain | 4 |
| surfaces | 3 |

| (Fiabilité, validation) | Fiches |
|---|---|
| elevee / verifie_source | 35 |
| moyenne / a_valider_par_professionnel | 2 |
| moyenne / verifie_source | 2 |

## 8. Corpus synthétique

- Cas : **28** (dev : 14, test : 14). Tous `origine: synthetique_test`.

| Phénomène | dev | test |
|---|---|---|
| abreviation | 2 | 0 |
| ambiguite | 2 | 1 |
| autocorrection | 2 | 1 |
| contradiction | 4 | 1 |
| erreur_transcription | 0 | 3 |
| hesitation | 2 | 1 |
| incomplet | 3 | 3 |
| informations_multiples | 3 | 0 |
| multi_elements | 1 | 3 |
| negation | 2 | 3 |
| nombre_oral | 9 | 7 |
| reference_anaphorique | 1 | 3 |
| terme_technique | 9 | 10 |
| unite | 6 | 6 |

## 9. Distributions

| Fichier | Octets | Jetons estimés |
|---|---|---|
| compact/champs.json | 22182 | 6300 |
| compact/concepts.json | 17804 | 5046 |
| compact/hotwords.txt | 2687 | 743 |
| compact/kb.json | 22255 | 6224 |
| compact/lexique.json | 63599 | 17954 |
| compact/meta.json | 699 | 197 |
| compact/noyau.md | 1775 | 494 |
| compact/regles.json | 36540 | 10318 |
| compact/tables.json | 5628 | 1601 |
| full/hotwords.txt | 2687 |  |
| full/noyau.md | 1775 |  |
| full/pack_complet.json | 769709 |  |
| full/releve_logement.schema.json | 23510 |  |

Budgets : compact_total_octets = 173169 (max 1000000); contexte_dynamique_jetons = borné par retrieve.select_context(budget=...) (max 1200); noyau_jetons = 493 (max 700)

## 10. Hors couverture (connu)

- Collectif (immeuble, parties communes) : seulement les champs de base ; les données d'entrée du DPE collectif (sources consultées) ne sont pas modélisées en détail.
- Coefficients b, Aiu/Aue, ponts thermiques forfaitaires, rendements : non modélisés (calcul hors périmètre) ; seules les données d'entrée relevées le sont.
- Position probable dans le volume chauffé : contrôle officiel non transposé (colonne non extraite).
- Diagnostics autres que le DPE : vocabulaire minimal et fiche de vue d'ensemble uniquement.
- Usage terrain réel (vocabulaire du cabinet, erreurs récurrentes) : non disponible — voir le guide de collecte Beuneche.
