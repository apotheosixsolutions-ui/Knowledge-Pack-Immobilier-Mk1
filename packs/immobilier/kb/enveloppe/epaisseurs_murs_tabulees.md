---
id: immo:kb:epaisseurs_murs_tabulees
titre: Épaisseurs de murs tabulées par matériau (table Umur0)
nature: modele_donnees
concepts:
- immo:c:materiau_structure_mur
- immo:c:epaisseur
mots_cles:
- Umur0
- épaisseur
- pierre
- brique
- parpaing
- béton banché
- cm
sources:
- id: src:ademe-observatoire-dpe
  ref: valeur_tables, table umur0
resume: 'La table Umur0 indexe U par matériau et épaisseur de structure (cm). Ex. : pierre de taille/moellons ≤20 à ≥80 ; blocs béton creux ≤20, 23, ≥25 ; brique alvéolaire 30 et 37,5 ; béton cellulaire
  15 à 37,5 ; pan de bois ≤8 à ≥32.'
fiabilite: elevee
validation: verifie_source
niveau: etendu
---
## Contenu (extrait de la table officielle, épaisseurs en cm)
| Matériau (libellé abrégé) | Épaisseurs tabulées |
|---|---|
| Pierre de taille et moellons, un seul matériau | ≤ 20, 25 … 75, ≥ 80 |
| Pierre de taille et moellons avec remplissage | 50 … 75, ≥ 80 |
| Pisé ou béton de terre | ≤ 40, 45 … 75, ≥ 80 |
| Pan de bois sans remplissage | ≤ 8, 10, 13, 18, 24, ≥ 32 |
| Bois (rondin) | ≤ 10, 15, 20, ≥ 25 |
| Briques pleines simples | ≤ 9, 12 … 60, ≥ 70 |
| Briques pleines doubles avec lame d'air | ≤ 20, 25 … 50, ≥ 60 |
| Briques creuses | ≤ 15, 18 … 38, ≥ 43 |
| Blocs de béton pleins | ≤ 20 … ≥ 40 |
| Blocs de béton creux | ≤ 20, 23, ≥ 25 |
| Béton banché | ≤ 20, 22,5 … 40, ≥ 45 |
| Brique terre cuite alvéolaire | 30, 37,5 |
| Béton cellulaire | 15 à 37,5 (pas de 2,5) |

## Usage
- L'épaisseur du modèle est en **centimètres** et exclut l'isolation (`epaisseur_structure`). Un « parpaing de vingt » dicté sans unité reste à confirmer (`immo:r:auto.unite_absente`).
- Ces valeurs ne sont pas des bornes : une épaisseur hors table n'est pas une erreur. Aucune règle n'en est dérivée.
