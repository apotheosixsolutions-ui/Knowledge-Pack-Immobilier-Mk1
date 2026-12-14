---
id: immo:kb:vitrage_variables_requises
titre: 'Vitrages : informations requises ou interdites selon le type'
nature: modele_donnees
concepts:
- immo:c:vitrage
- immo:c:simple_vitrage
- immo:c:double_vitrage
- immo:c:triple_vitrage
- immo:c:vitrage_faible_emissivite
- immo:c:lame_gaz
mots_cles:
- simple vitrage
- double vitrage
- lame
- argon
- VIR
- variables requises
sources:
- id: src:ademe-observatoire-dpe
  ref: enum type_vitrage (variables_requises / variables_interdites)
resume: 'Simple vitrage : épaisseur de lame et gaz interdits. Double, triple vitrage et survitrage : épaisseur de lame, gaz de la lame et VIR requis. Brique de verre et polycarbonate : sans ces variables.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Contenu de la nomenclature officielle `ademe.type_vitrage`
| Code | Vitrage | Variables |
|---|---|---|
| 1 | Simple vitrage | interdites : `epaisseur_lame`, `enum_type_gaz_lame_id` |
| 2 | Double vitrage | requises : `epaisseur_lame`, `enum_type_gaz_lame_id`, `vitrage_vir` |
| 3 | Triple vitrage | requises : idem |
| 4 | Survitrage | requises : idem |
| 5 | Brique de verre | — |
| 6 | Polycarbonate | — |

## Transposition
Obligations contextuelles de `baies.gaz_lame`, `baies.epaisseur_lame` et `baies.vir` (double et triple ; le survitrage, rattaché à la famille des vitrages, est à confirmer), et règle `immo:r:simple_vitrage_lame_renseignee`. Une composition dictée « 4/16/4 » donne une lame de 16 mm.
