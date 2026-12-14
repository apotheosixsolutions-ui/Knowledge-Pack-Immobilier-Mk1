---
id: immo:kb:isolation_inconnue_valeurs_defaut
titre: 'Isolation de type ou d''état inconnu : hypothèses par défaut (ponts thermiques)'
nature: methode_terrain
concepts:
- immo:c:isolation_inconnue
- immo:c:isolation_type_inconnu
- immo:c:pont_thermique
mots_cles:
- isolation inconnue
- avant 1975
- terre-plein 2001
- hourdis polystyrène
- isolation sous chape
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: p.61 (ZOOM ponts thermiques, 01 Isolation des parois opaques)
resume: 'Type d''isolation indiscernable : murs ITI, planchers bas et hauts ITE. État inconnu : non isolé avant 1975 ; à partir de 1975 murs ITI, plafonds ITE, terre-plein non isolé avant 2001 puis ITE,
  autres planchers ITE. Hourdis polystyrène = ITE ; ossature bois = ITR.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que dit la source (guide p.61, pour le traitement des ponts thermiques)
- Type d'isolation impossible à distinguer : murs → isolation intérieure ; planchers bas → extérieure ; planchers hauts → extérieure.
- Planchers bas : isolation intérieure = sous chape ; extérieure = en sous-face ; hourdis polystyrène = isolation extérieure ; ossature isolée entre ossatures = extérieure.
- Planchers hauts : intérieure = sous plancher haut ; extérieure = sur plancher haut. Murs à ossature bois = isolation répartie.
- État d'isolation inconnu : bâtiments d'avant 1975 → non isolé ; à partir de 1975 → murs isolés par l'intérieur, plafonds par l'extérieur, planchers sur terre-plein non isolés avant 2001 et isolés par l'extérieur à partir de 2001, autres planchers isolés par l'extérieur.

## Usage dans le relevé
Ces hypothèses sont appliquées par le logiciel de calcul, **pas par le pack** : le relevé enregistre `isolation_inconnue` (statut constaté), jamais l'hypothèse par défaut à la place du constat. Le guide formule des règles proches pour le calcul du coefficient b (p.56, voir `immo:kb:coefficient_b_parois_lnc`).
