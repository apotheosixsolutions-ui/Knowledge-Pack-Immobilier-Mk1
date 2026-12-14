---
id: immo:kb:surface_reference_dpe
titre: Surface de référence du DPE
nature: reglementaire
concepts:
- immo:c:surface_reference_dpe
- immo:c:surface_habitable
mots_cles:
- surface de référence
- véranda chauffée
- 1,80 m
- tantièmes
- tolérance 5 %
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: p.48-50 et annexe 1 p.83
resume: Surface de référence = SHAB + vérandas chauffées + locaux chauffés pour l'occupation humaine de HSP ≥ 1,80 m (arrêté du 25/03/2024). Le diagnostiqueur mesure (ou vérifie les documents) ; tolérance
  de 5 %. Emprise des murs exclue ; loggia fermée et chauffée incluse.
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que dit la source
- p.48 : la surface de référence est définie par l'arrêté du 25 mars 2024 : « la surface habitable du bâtiment, à laquelle il est ajoutée les surfaces des vérandas chauffées ainsi que les surfaces des locaux chauffés pour l'usage principal d'occupation humaine, d'une hauteur sous plafond d'au moins 1,80 m ».
- p.49 : elle ne vise pas à vérifier la surface Carrez, la surface utile ni les critères d'habitabilité ou de décence. Preuves : certificat de surface habitable, étude thermique, plans d'exécution, données du syndic ; sinon le diagnostiqueur mesure et vérifie la cohérence des documents.
- p.49 : l'emprise des murs et cloisons n'est jamais intégrée ; une loggia fermée et chauffée est prise en compte.
- p.50 et p.83 : « Une tolérance de 5 % est acceptable » ; tantièmes de chauffage en dernier recours (DPE immeuble). Relevés non acceptés (p.83) : DPE antérieur, plans non faits par un métreur ou un architecte, information orale, bail, surface imposable.

## Usage dans le relevé
Champs `bien.surface_habitable` et `bien.surface_reference` ; règle `immo:r:surface_reference_inferieure_shab`.
