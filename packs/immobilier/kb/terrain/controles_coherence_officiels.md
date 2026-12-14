---
id: immo:kb:controles_coherence_officiels
titre: 'Contrôles de cohérence officiels : vue d''ensemble et transposition'
nature: modele_donnees
concepts:
- immo:c:dpe
mots_cles:
- contrôle de cohérence
- bloquant
- avertissement
- observatoire
sources:
- id: src:ademe-observatoire-dpe
  ref: svc_controle_coherence/controle_coherence (commit 1ecc4f27)
- id: src:ademe-observatoire-dpe
  ref: 'versions.yml : controle_coherence_dpe 1.25.2'
resume: 'L''ADEME publie le code de ses contrôles de cohérence (v1.25.2) : erreurs bloquantes et avertissements sur le XML du DPE. Le pack en transpose une partie sur le relevé de terrain (adjacences, énergies,
  épaisseurs, surfaces, vitrages, PAC air/air, dates), avec la source citée.'
fiabilite: elevee
validation: verifie_source
niveau: etendu
---
## Contrôles consultés et transposés
| Contrôle officiel | Gravité officielle | Règle du pack |
|---|---|---|
| adjacence / type de paroi | critique | `immo:r:adjacence_incompatible_paroi` |
| énergie / générateur (chauffage, ECS) | bloquant / futur bloquant | `immo:r:energie_incompatible_generateur_*` |
| épaisseur d'isolant (2–50 cm), de structure (8–100 cm) | majeur / mineur | `immo:r:epaisseur_*_hors_plage` |
| matériau connu sans épaisseur | critique | obligation `parois.epaisseur_structure` |
| période d'isolation < période de construction | majeur | `immo:r:isolation_anterieure_construction` |
| baie sans mur extérieur de même orientation | mineur | `immo:r:baie_sans_mur_exterieur_meme_orientation` |
| surfaces des installations ≤ surface de référence + 1 m² | bloquant | `immo:r:surface_*_superieure_reference` |
| variables requises / interdites (vitrage) | — | obligations `baies.*`, `immo:r:simple_vitrage_lame_renseignee` |
| PAC air/air sans climatisation | bloquant | `immo:r:pac_air_air_sans_refroidissement` |
| ventilation plus ancienne que la construction | avertissement | `immo:r:ventilation_anterieure_construction` (sur années) |
| double fenêtre sans sous-élément | bloquant | `immo:r:double_fenetre_a_confirmer` (partiel) |

## Non transposés (hors périmètre du relevé ou données absentes)
Contrôles d'étiquette et de consommations, tables de valeurs, coefficient b et Aue, paroi lourde, position dans le volume chauffé, rendements, contrôles administratifs.
