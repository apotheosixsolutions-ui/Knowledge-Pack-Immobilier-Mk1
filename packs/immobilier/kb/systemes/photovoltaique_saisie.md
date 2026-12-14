---
id: immo:kb:photovoltaique_saisie
titre: 'Production photovoltaïque : données à relever et preuves'
nature: methode_terrain
concepts:
- immo:c:panneau_photovoltaique
mots_cles:
- photovoltaïque
- PV
- modules
- 1,6 m²
- facture
- preuve
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: p.78 et annexe 1 p.95
resume: 'Données : surface des panneaux (à défaut nombre de modules × 1,6 m²), orientation, inclinaison. Preuves : facture ou bon de livraison, mesure si toiture accessible et sûre, comptage des modules
  en dernier recours. Ne pas saisir d''installation sans preuve ; information orale, photo non certifiée et DPE antérieur non acceptés.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que dit la source
- p.78 : seules données d'entrée : surface des panneaux (à défaut, le nombre de modules), orientation, inclinaison. Une facture ou un bon de livraison précisant la surface « semble le plus efficace » ; mesure possible uniquement en sécurité ; « En dernier recours une estimation de la surface en comptant le nombre de modules est possible. Ce nombre de module est alors multiplié par défaut par 1,6 m². » Même en revente totale, la surface doit être saisie (autoconsommation forfaitaire). En collectif, proratiser par le ratio de surfaces de référence.
- p.95 (annexe 1) : « Ne pas saisir d'installation solaire s'il n'y a aucune preuve. » Relevés non acceptés : information orale, photo non certifiée par syndic, DPE antérieur.

## Transposition
Règles `immo:r:pv_sans_preuve` et `immo:r:pv_surface_par_module`.
