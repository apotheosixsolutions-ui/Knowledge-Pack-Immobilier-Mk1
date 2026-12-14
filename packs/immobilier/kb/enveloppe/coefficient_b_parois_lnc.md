---
id: immo:kb:coefficient_b_parois_lnc
titre: 'Parois donnant sur un local non chauffé : état d''isolation pour le coefficient b'
nature: methode_terrain
concepts:
- immo:c:local_non_chauffe
- immo:c:coefficient_b
mots_cles:
- coefficient b
- Aiu
- Aue
- local non chauffé
- 50 %
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: p.56
resume: 'Pour b : parois en double vitrage et portes considérées non isolées, triple vitrage isolé ; une paroi est isolée si plus de 50 % de sa surface l''est. Données : type de local non chauffé, isolation
  des parois donnant sur le LNC, isolation des parois du LNC. Un local sans paroi sur l''extérieur ou le sol (Aue = 0) est considéré chauffé.'
fiabilite: elevee
validation: verifie_source
niveau: etendu
---
## Ce que dit la source (guide p.56)
- Données du calcul de b : type de local non chauffé (garage, comble, circulation…), état d'isolation des parois donnant sur le local, état d'isolation des parois du local.
- « Les parois en double vitrage et les portes seront considérées comme non isolées pour le calcul de b. Les parois en triple vitrage seront considérées comme isolées. »
- « Les parois sont considérées comme isolées si plus de 50% de leur surface est isolée. »
- Un local ne donnant ni sur l'extérieur ni sur le sol (Aue = 0) est considéré comme chauffé ; la paroi qui l'en sépare n'est pas déperditive. Le calcul se fait avec les parois du même niveau que le lot.

## Usage dans le relevé
Le dictionnaire de données ne porte pas encore Aiu / Aue (extension prévue) ; décrire le local non chauffé par l'adjacence et des observations. Le contrôle officiel compare aussi l'isolation déclarée pour b et celle de la paroi (avertissement).
