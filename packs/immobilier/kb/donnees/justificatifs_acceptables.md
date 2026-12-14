---
id: immo:kb:justificatifs_acceptables
titre: Types de justificatifs reconnus par le modèle de données
nature: modele_donnees
concepts:
- immo:c:justificatif
- immo:c:document_justificatif
mots_cles:
- facture
- notice
- permis de construire
- relevé de propriété
- photographies de travaux
- MaPrimeRénov
sources:
- id: src:ademe-observatoire-dpe
  ref: enum type_justificatif (20 valeurs)
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: partie « Les justificatifs acceptables » et annexe 1
resume: 'Le modèle ADEME code 20 types de justificatifs : plans, relevé de propriété, permis de construire, étude thermique, factures de travaux mentionnant l''adresse, photos de travaux identifiant le
  bien, justificatifs de crédit d''impôt/prime, notices d''équipements, contrats d''entretien…'
fiabilite: elevee
validation: verifie_source
niveau: etendu
---
## Valeurs de la nomenclature officielle `ademe.type_justificatif` (extrait)
1 plans ; 2 plan de situation / de masse ; 3 diagnostic surface habitable ; 4 avis de taxe d'habitation ; 5 relevé de propriété ; 6 règlement de copropriété ; 7–8 descriptifs d'équipements collectifs / non visités ; 9 contrat de maintenance ; 10 notices techniques ; 11 permis de construire ; 12 étude thermique réglementaire ; 13 rapport de perméabilité ; 14 rapport de sondage ; 15 factures de travaux ou bordereaux de livraison **mentionnant l'adresse du bien** ; 16 photographies des travaux d'isolation **permettant d'identifier le bien et la paroi** ; 17 justificatifs de crédit d'impôt ou prime (CITE, MaPrimeRénov') ; 18 déclaration préalable de travaux ; 19 cahier des charges ; 20 url/api.

## Usage dans le relevé
- Collection `justificatifs` (type = code de cette nomenclature) ; les valeurs y font référence par `justificatif`.
- Le guide précise, donnée par donnée, quels justificatifs sont acceptés (priorités 1 à 3) : le pack n'encode pas encore ces tableaux (voir rapport d'incertitudes).
