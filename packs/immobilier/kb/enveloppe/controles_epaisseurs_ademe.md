---
id: immo:kb:controles_epaisseurs_ademe
titre: Contrôles officiels des épaisseurs (isolant, structure)
nature: modele_donnees
concepts:
- immo:c:epaisseur
- immo:c:isolant
mots_cles:
- épaisseur d'isolant
- épaisseur de structure
- 2 cm
- 50 cm
- 8 cm
- 100 cm
- erreur d'unité
sources:
- id: src:ademe-observatoire-dpe
  ref: svc_controle_coherence/controle_coherence (commit 1ecc4f27)
resume: 'Contrôle officiel : épaisseur d''isolant < 2 cm ou > 50 cm et épaisseur de structure < 8 cm ou > 100 cm signalées (« vérifiez que l''épaisseur a bien été fournie en cm ») ; matériau de mur connu
  sans épaisseur = critique.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que fait le contrôle officiel (`controle_coherence_enveloppe`)
- `epaisseur_isolation` > 50 cm ou < 2 cm → avertissement majeur « vérifiez que l'épaisseur a bien été fournie en cm ».
- `epaisseur_structure` > 100 cm (mineur) ou < 8 cm (majeur).
- Matériau de mur connu (hors « inconnu » et « cloison de plâtre ») sans `epaisseur_structure` → critique.
- Période d'isolation antérieure à la période de construction → majeur.
- Baie dont l'orientation ne correspond à aucun mur extérieur (ou sur véranda) → mineur.
- `epaisseur_isolation` : en cas de plusieurs isolants, sommer les épaisseurs (description du modèle de données).

## Transposition dans le pack
Règles `immo:r:epaisseur_isolation_hors_plage`, `immo:r:epaisseur_structure_hors_plage`, `immo:r:isolation_anterieure_construction`, `immo:r:baie_sans_mur_exterieur_meme_orientation`, et obligation contextuelle de `parois.epaisseur_structure`. Les seuils sont appliqués après conversion d'unité.
