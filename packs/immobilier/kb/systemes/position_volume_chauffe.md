---
id: immo:kb:position_volume_chauffe
titre: Générateur dans ou hors du volume chauffé
nature: modele_donnees
concepts:
- immo:c:generateur
mots_cles:
- volume chauffé
- chaufferie
- position du générateur
sources:
- id: src:ademe-observatoire-dpe
  ref: svc_controle_coherence/controle_coherence (commit 1ecc4f27)
- id: src:ademe-observatoire-dpe
  ref: tables type_generateur_ch / type_generateur_ecs, colonne position_probable_volume_chauffe
resume: 'Le contrôle officiel compare la position déclarée (dans / hors volume chauffé) à la position probable du type de générateur : en appartement, probable dans le volume ; installation collective :
  probable hors volume. Écart = avertissement « inhabituel ».'
fiabilite: elevee
validation: verifie_source
niveau: etendu
---
## Ce que fait le contrôle officiel (`controle_coherence_systeme`)
- La table des générateurs indique une position probable (dans / hors volume chauffé).
- Hors maison individuelle, la position probable est « dans le volume chauffé » ; pour une installation collective, « hors volume ».
- Écart : avertissement « ceci est inhabituel pour cette combinaison installation/générateur ».

## Usage
Champ `en_volume_chauffe` des générateurs. Non transposé en règle (la colonne `position_probable_volume_chauffe` n'a pas été extraite dans les nomenclatures du pack) : extension prévue.
