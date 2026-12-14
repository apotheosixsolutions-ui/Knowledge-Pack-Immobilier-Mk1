---
id: immo:kb:ventilation_categories
titre: Catégories de ventilation du modèle officiel
nature: modele_donnees
concepts:
- immo:c:systeme_ventilation
mots_cles:
- VMC
- hygro A
- hygro B
- double flux
- ventilation naturelle
- ouverture des fenêtres
sources:
- id: src:ademe-observatoire-dpe
  ref: enum type_ventilation (38 valeurs), colonne categorie_open_data
resume: 'Catégories : aération par ouverture des fenêtres ; entrées d''air hautes et basses ; VMC SF autoréglable, hygro A, hygro B, gaz ; VMC basse pression ; VMC DF individuelle / collective ; ventilation
  naturelle par conduit ; hybride ; mécanique sur conduit existant ; puits climatique. Plusieurs valeurs distinguent la période d''installation.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Contenu
38 valeurs regroupées en 15 catégories : aération par ouverture des fenêtres ; ventilation par entrées d'air hautes et basses ; VMC simple flux autoréglable, hygro A, hygro B, gaz ; VMC basse pression autoréglable, hygro A, hygro B ; VMC double flux individuelle ou collective ; ventilation naturelle par conduit ; ventilation hybride ; ventilation mécanique sur conduit existant ; puits climatique. Des valeurs distinctes existent selon la période (par exemple « VMC SF Auto réglable après 2012 ») et la table porte une colonne de période de construction utilisée par un contrôle officiel.

## Usage
- L'absence de système se décrit explicitement (« aération par ouverture des fenêtres ») : ne jamais conclure à l'absence de ventilation faute de mention (règle `immo:r:releve_sans_ventilation`).
- Hygro A / hygro B : confusion d'une lettre, à fort impact (lexique).
