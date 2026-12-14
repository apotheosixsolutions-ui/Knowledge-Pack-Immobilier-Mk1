---
id: immo:kb:surfaces_installations
titre: Surfaces des installations et surface de référence
nature: modele_donnees
concepts:
- immo:c:surface_reference_dpe
- immo:c:installation
mots_cles:
- surface chauffée
- surface ventilée
- surface climatisée
- tolérance 1 m²
sources:
- id: src:ademe-observatoire-dpe
  ref: controle_coherence_surfaces
resume: 'Contrôle bloquant : la somme des surfaces chauffées, ventilées, climatisées et des surfaces des installations d''ECS ne doit pas dépasser la surface de référence de plus de 1 m². Surface totale
  d''un mur ≥ surface opaque (tolérance 1 m²).'
fiabilite: elevee
validation: verifie_source
niveau: etendu
---
## Ce que fait le contrôle officiel (`controle_coherence_surfaces`, eps = 1 m²)
- Mur : surface totale ≥ surface opaque − 1 ; surface Aiu ≥ surface opaque − 1 (si renseignée).
- Somme des surfaces chauffées, ventilées, climatisées, et des surfaces des installations ECS ≤ surface de référence + 1 m² (bloquant).
- Surface de référence absente : bloquant.

## Transposition
Règles `immo:r:surface_chauffee_superieure_reference`, `…_ventilee_…`, `…_climatisee_…`, `immo:r:surface_baies_superieure_paroi`.
