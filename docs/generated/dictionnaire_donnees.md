# Dictionnaire de données — Relevé de terrain — DPE logement (existant)

> Généré par `tools/build/build_schemas.py` depuis `packs/immobilier/schemas/releve_logement.fields.yaml` (version 0.1.0). Ne pas modifier à la main.

Chaque champ est une **valeur enveloppée** (`urn:kp:core:valeur`) : valeur, unité, provenance, canal, statut, confiance, extrait, alternatives, corrections.
Colonne « Obligatoire » : `toujours`, `non`, ou condition contextuelle (langage des règles). « Plage » : physique (au-delà = impossibilité) / plausible (au-delà = inhabituel), dans l'unité de référence.

## `bien` — Bien diagnostiqué (objet unique)

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type_batiment` | Type de bien | concept ⊂ `immo:c:entite` parmi `maison_individuelle`, `appartement`, `immeuble_collectif` |  |  | toujours | `caracteristique_generale.enum_methode_application_dpe_log_id (partiel)` |
| `annee_construction` | Année de construction | annee |  | [1000, 2100] / [1700, 2100] | si `not has('periode_construction')` | `caracteristique_generale.annee_construction` |
| `periode_construction` | Période de construction | code `ademe.periode_construction` |  |  | si `not has('annee_construction')` | `caracteristique_generale.enum_periode_construction_id` |
| `surface_habitable` | Surface habitable (logement) | nombre | m2 | [1, 100000] / [9, 600] | toujours | `caracteristique_generale.surface_habitable_logement` |
| `surface_reference` | Surface de référence DPE | nombre | m2 | [1, 100000] / [9, 600] | non |  |
| `hauteur_sous_plafond` | Hauteur moyenne sous plafond | nombre | m | [1.0, 20] / [2.0, 4.5] | toujours | `caracteristique_generale.hsp` |
| `nombre_niveaux_logement` | Nombre de niveaux du logement | entier |  | [1, 50] / [1, 4] | non | `caracteristique_generale.nombre_niveau_logement` |
| `nombre_niveaux_immeuble` | Nombre de niveaux de l'immeuble | entier |  | [1, 200] / [1, 30] | si `is_a(v('type_batiment'), 'immo:c:appartement')` | `caracteristique_generale.nombre_niveau_immeuble` |
| `position_etage` | Position de l'étage du logement | code `ademe.position_etage_logement` |  |  | non |  |
| `typologie` | Typologie (T1…T7) | code `ademe.typologie_logement` |  |  | non |  |
| `departement` | Département (code) | texte |  |  | non |  |
| `zone_climatique` | Zone climatique | code `ademe.zone_climatique` |  |  | non | `meteo.enum_zone_climatique_id` |
| `altitude` | Altitude | nombre | m | [-10, 4810] / [0, 2000] | non | `meteo.altitude` |
| `materiaux_anciens` | Bâtiment en matériaux anciens | booleen |  |  | non | `meteo.batiment_materiaux_anciens` |
| `inertie` | Classe d'inertie | code `ademe.classe_inertie` |  |  | non |  |

## `pieces` — Pièces et locaux du logement (collection)

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `nom` | Nom donné par l'opérateur | texte |  |  | non |  |
| `type` | Type de pièce | concept ⊂ `immo:c:local` |  |  | toujours |  |
| `niveau` | Niveau (RDC, R+1…) | texte |  |  | non |  |
| `surface` | Surface | nombre | m2 | [0.1, 5000] / [0.8, 120] | non |  |
| `hauteur_sous_plafond` | Hauteur sous plafond | nombre | m | [0.5, 20] / [1.8, 4.5] | non |  |
| `chauffee` | Pièce chauffée | booleen |  |  | non |  |

## `parois` — Parois opaques (murs, planchers bas, planchers hauts) (collection)

Correspondance ADEME indicative : `enveloppe.mur_collection / plancher_bas_collection / plancher_haut_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type de paroi | concept ⊂ `immo:c:paroi_opaque` |  |  | toujours |  |
| `description` | Désignation libre | texte |  |  | non | `description` |
| `adjacence` | Donne sur | concept ⊂ `immo:c:espace_adjacent` |  |  | toujours | `enum_type_adjacence_id` |
| `orientation` | Orientation | concept ⊂ `immo:c:orientation` |  |  | si `is_a(v('type'), 'immo:c:mur') and is_a(v('adjacence'), 'immo:c:exterieur')` | `mur.enum_orientation_id` |
| `materiau` | Matériau de structure (mur) | concept ⊂ `immo:c:materiau_structure_mur` |  |  | si `is_a(v('type'), 'immo:c:mur')` | `mur.enum_materiaux_structure_mur_id` |
| `type_plancher` | Type de plancher | concept ⊂ `immo:c:systeme_constructif` |  |  | si `is_a(v('type'), 'immo:c:plancher_bas') or is_a(v('type'), 'immo:c:plancher_haut')` | `plancher_bas.enum_type_plancher_bas_id / plancher_haut.enum_type_plancher_haut_id` |
| `epaisseur_structure` | Épaisseur de la structure | nombre | m | [0.01, 3.0] | si `is_a(v('type'), 'immo:c:mur') and has('materiau')` | `mur.epaisseur_structure (cm)` |
| `surface` | Surface de la paroi (opaque ou totale à préciser) | nombre | m2 | [0.01, 100000] / [0.3, 400] | toujours | `surface_paroi_opaque / surface_paroi_totale` |
| `surface_totale_incluant_baies` | La surface donnée inclut les baies | booleen |  |  | non |  |
| `isolation` | Isolation | concept ⊂ `immo:c:isolation_thermique` |  |  | toujours | `enum_type_isolation_id` |
| `isolant` | Nature de l'isolant | concept ⊂ `immo:c:isolant` |  |  | non |  |
| `epaisseur_isolation` | Épaisseur d'isolant | nombre | m | [0.001, 1.5] | non | `epaisseur_isolation (cm)` |
| `resistance_isolation` | Résistance thermique de l'isolant | nombre | m2K/W | [0.01, 20] / [0.5, 12] | non | `resistance_isolation` |
| `annee_isolation` | Année d'isolation | annee |  | [1900, 2100] / [1960, 2100] | non |  |
| `periode_isolation` | Période d'isolation | code `ademe.periode_isolation` |  |  | non | `enum_periode_isolation_id` |
| `doublage` | Doublage | concept ⊂ `immo:c:doublage` |  |  | non | `mur.enum_type_doublage_id` |
| `u_saisi` | Coefficient U connu (justifié) | nombre | W/m2K | [0.05, 6] / [0.1, 4] | non |  |
| `piece` | Pièce concernée | réf. → `pieces` |  |  | non |  |
| `justificatif` | Justificatif | réf. → `justificatifs` |  |  | non |  |

## `baies` — Baies vitrées (fenêtres, portes-fenêtres, fenêtres de toit…) (collection)

Correspondance ADEME indicative : `enveloppe.baie_vitree_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type de baie | concept ⊂ `immo:c:baie` |  |  | toujours | `enum_type_baie_id` |
| `paroi` | Paroi support | réf. → `parois` |  |  | toujours | `reference_paroi` |
| `menuiserie` | Matériau de menuiserie | concept ⊂ `immo:c:menuiserie` |  |  | si `not (is_a(v('type'), 'immo:c:brique_de_verre') or is_a(v('type'), 'immo:c:paroi_polycarbonate'))` | `enum_type_materiaux_menuiserie_id` |
| `vitrage` | Type de vitrage | concept ⊂ `immo:c:vitrage` |  |  | si `not (is_a(v('type'), 'immo:c:brique_de_verre') or is_a(v('type'), 'immo:c:paroi_polycarbonate'))` | `enum_type_vitrage_id` |
| `gaz_lame` | Gaz de la lame | code `ademe.type_gaz_lame` |  |  | si `is_a(v('vitrage'), 'immo:c:double_vitrage') or is_a(v('vitrage'), 'immo:c:triple_vitrage')` | `enum_type_gaz_lame_id` |
| `epaisseur_lame` | Épaisseur de la lame | nombre | m | [0.001, 0.1] | si `is_a(v('vitrage'), 'immo:c:double_vitrage') or is_a(v('vitrage'), 'immo:c:triple_vitrage')` | `epaisseur_lame (mm)` |
| `vir` | Vitrage à isolation renforcée | booleen |  |  | si `is_a(v('vitrage'), 'immo:c:double_vitrage') or is_a(v('vitrage'), 'immo:c:triple_vitrage')` | `vitrage_vir` |
| `orientation` | Orientation | concept ⊂ `immo:c:orientation` |  |  | toujours | `enum_orientation_id` |
| `inclinaison` | Inclinaison | code `ademe.inclinaison_vitrage` |  |  | non | `enum_inclinaison_vitrage_id` |
| `largeur` | Largeur (tableau) | nombre | m | [0.05, 30] / [0.2, 6] | non |  |
| `hauteur` | Hauteur (tableau) | nombre | m | [0.05, 15] / [0.2, 3.5] | non |  |
| `surface` | Surface d'une baie | nombre | m2 | [0.01, 500] / [0.1, 15] | si `not (has('largeur') and has('hauteur'))` | `surface_totale_baie (toutes baies identiques)` |
| `nombre` | Nombre de baies identiques | entier |  | [1, 500] / [1, 20] | non | `nb_baie` |
| `fermeture` | Fermeture | concept ⊂ `immo:c:fermeture` |  |  | non | `enum_type_fermeture_id` |
| `sans_fermeture` | Absence de fermeture constatée | booleen |  |  | non |  |
| `type_pose` | Type de pose | concept ⊂ `immo:c:type_pose` |  |  | non | `enum_type_pose_id` |
| `double_fenetre` | Double fenêtre | booleen |  |  | non | `double_fenetre` |
| `uw_saisi` | Uw connu (justifié) | nombre | W/m2K | [0.3, 7] / [0.6, 6] | non | `uw_saisi` |
| `masque` | Masque | concept ⊂ `immo:c:masque` |  |  | non |  |
| `annee_installation` | Année de pose | annee |  | [1800, 2100] / [1950, 2100] | non |  |
| `justificatif` | Justificatif | réf. → `justificatifs` |  |  | non |  |

## `portes` — Portes (collection)

Correspondance ADEME indicative : `enveloppe.porte_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type de porte | concept ⊂ `immo:c:porte` |  |  | toujours | `enum_type_porte_id` |
| `paroi` | Paroi support | réf. → `parois` |  |  | non |  |
| `adjacence` | Donne sur | concept ⊂ `immo:c:espace_adjacent` |  |  | toujours | `enum_type_adjacence_id` |
| `menuiserie` | Matériau | concept ⊂ `immo:c:menuiserie` |  |  | non |  |
| `surface` | Surface | nombre | m2 | [0.1, 50] | toujours | `surface_porte` |
| `nombre` | Nombre | entier |  | [1, 100] / [1, 5] | non | `nb_porte` |

## `ponts_thermiques` — Ponts thermiques (liaisons) (collection)

Correspondance ADEME indicative : `enveloppe.pont_thermique_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `liaison` | Type de liaison | concept ⊂ `immo:c:pont_thermique` |  |  | toujours | `enum_type_liaison_id` |
| `paroi_1` | Première paroi | réf. → `parois` |  |  | non | `reference_1` |
| `paroi_2` | Seconde paroi ou baie | réf. → `parois` |  |  | non | `reference_2` |
| `longueur` | Longueur (0 si absent) | nombre | m | [0, 10000] / [0, 200] | toujours | `l` |

## `generateurs_chauffage` — Générateurs de chauffage (collection)

Correspondance ADEME indicative : `installation_chauffage_collection.installation_chauffage.generateur_chauffage_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type de générateur | concept ⊂ `immo:c:generateur_chauffage` |  |  | toujours | `enum_type_generateur_ch_id` |
| `energie` | Énergie | concept ⊂ `immo:c:energie` |  |  | toujours | `enum_type_energie_id` |
| `installation` | Installation individuelle ou collective | concept ⊂ `immo:c:installation` parmi `installation_individuelle`, `installation_collective` |  |  | toujours | `installation_chauffage.enum_type_installation_id` |
| `annee_installation` | Année d'installation | annee |  | [1900, 2100] / [1960, 2100] | non |  |
| `puissance_nominale` | Puissance nominale | nombre | kW | [0.1, 20000] | non |  |
| `en_volume_chauffe` | Situé dans le volume chauffé | booleen |  |  | non | `position_volume_chauffe` |
| `ventouse` | Évacuation par ventouse | booleen |  |  | non | `presence_ventouse` |
| `assure_ecs` | Assure aussi l'ECS (générateur mixte) | booleen |  |  | non | `enum_usage_generateur_id` |
| `nombre` | Nombre d'appareils identiques | entier |  | [1, 500] / [1, 15] | non |  |
| `justificatif` | Justificatif | réf. → `justificatifs` |  |  | non |  |

## `emetteurs` — Émetteurs de chauffage (réseau hydraulique ou aéraulique) (collection)

Correspondance ADEME indicative : `installation_chauffage.emetteur_chauffage_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type d'émetteur | concept ⊂ `immo:c:emetteur` |  |  | toujours | `enum_type_emission_distribution_id (via type_emission_distribution)` |
| `generateur` | Générateur alimentant | réf. → `generateurs_chauffage` |  |  | non |  |
| `regulation` | Régulation | concept ⊂ `immo:c:organe_regulation` |  |  | non |  |
| `temperature_distribution` | Température de distribution | code `ademe.temp_distribution_ch` |  |  | non |  |
| `surface_chauffee` | Surface chauffée | nombre | m2 | [0.1, 100000] / [5, 600] | non |  |

## `generateurs_ecs` — Production d'eau chaude sanitaire (collection)

Correspondance ADEME indicative : `installation_ecs_collection.installation_ecs.generateur_ecs_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type de production ECS | concept ⊂ `immo:c:generateur_ecs` |  |  | toujours | `enum_type_generateur_ecs_id` |
| `energie` | Énergie | concept ⊂ `immo:c:energie` |  |  | toujours | `enum_type_energie_id` |
| `installation` | Installation individuelle ou collective | concept ⊂ `immo:c:installation` parmi `installation_individuelle`, `installation_collective` |  |  | toujours |  |
| `volume_stockage` | Volume de stockage | nombre | m3 | [0.001, 100] / [0.01, 0.5] | si `is_a(v('type'), 'immo:c:chauffe_eau_electrique') or is_a(v('type'), 'immo:c:chauffe_eau_thermodynamique')` | `volume_stockage (L)` |
| `generateur_chauffage` | Générateur de chauffage assurant l'ECS | réf. → `generateurs_chauffage` |  |  | si `is_a(v('type'), 'immo:c:chaudiere_production_ecs')` | `reference_generateur_mixte` |
| `annee_installation` | Année d'installation | annee |  | [1900, 2100] / [1960, 2100] | non |  |
| `en_volume_chauffe` | Situé dans le volume chauffé | booleen |  |  | non | `position_volume_chauffe` |
| `justificatif` | Justificatif | réf. → `justificatifs` |  |  | non |  |

## `ventilations` — Ventilation (collection)

Correspondance ADEME indicative : `ventilation_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type de ventilation | concept ⊂ `immo:c:systeme_ventilation` |  |  | toujours | `enum_type_ventilation_id` |
| `annee_installation` | Année d'installation | annee |  | [1950, 2100] / [1970, 2100] | non | `ventilation_post_2012` |
| `surface_ventilee` | Surface ventilée | nombre | m2 | [0.1, 100000] / [5, 600] | non | `surface_ventile` |

## `climatisations` — Refroidissement (collection)

Correspondance ADEME indicative : `climatisation_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Système de refroidissement | concept ⊂ `immo:c:equipement` parmi `systeme_refroidissement`, `climatiseur_split`, `climatiseur_mobile`, `reseau_froid`, `pac_air_air`, `pac_air_eau`, `pac_eau_eau`, `pac_geothermique` |  |  | toujours | `enum_type_generateur_fr_id` |
| `energie` | Énergie | concept ⊂ `immo:c:energie` |  |  | non | `enum_type_energie_id` |
| `surface_climatisee` | Surface climatisée | nombre | m2 | [0.1, 100000] / [5, 600] | non | `surface_clim` |

## `productions_enr` — Production d'énergie renouvelable (collection)

Correspondance ADEME indicative : `production_elec_enr`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type de production | concept ⊂ `immo:c:equipement` parmi `panneau_photovoltaique`, `capteur_solaire_thermique`, `eolienne`, `cogeneration` |  |  | toujours |  |
| `surface_capteurs` | Surface de capteurs | nombre | m2 | [0.1, 100000] / [1, 100] | si `not has('nombre_modules')` | `panneaux_pv.surface_totale_capteurs` |
| `nombre_modules` | Nombre de modules | entier |  | [1, 100000] / [1, 60] | si `not has('surface_capteurs')` | `panneaux_pv.nombre_module` |
| `orientation` | Orientation | concept ⊂ `immo:c:orientation` |  |  | non | `enum_orientation_pv_id` |
| `inclinaison` | Inclinaison | nombre | deg | [0, 90] / [0, 60] | non | `enum_inclinaison_pv_id` |
| `justificatif` | Justificatif de l'installation | réf. → `justificatifs` |  |  | non |  |

## `justificatifs` — Justificatifs consultés (collection)

Correspondance ADEME indicative : `justificatif_collection`

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `type` | Type de justificatif | code `ademe.type_justificatif` |  |  | toujours | `enum_type_justificatif_id` |
| `description` | Description | texte |  |  | non |  |
| `date` | Date du document | texte |  |  | non |  |

## `observations` — Observations libres (non structurées) (collection)

| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |
|---|---|---|---|---|---|---|
| `texte` | Texte | texte |  |  | toujours |  |
| `objet` | Objet concerné (toute collection) | réf. → `*` |  |  | non |  |

