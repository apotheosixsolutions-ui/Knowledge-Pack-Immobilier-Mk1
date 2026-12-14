---
id: immo:kb:double_fenetre
titre: Double fenêtre
nature: modele_donnees
concepts:
- immo:c:double_fenetre
mots_cles:
- double fenêtre
- double vitrage
- deux menuiseries
sources:
- id: src:ademe-observatoire-dpe
  ref: 'controle_coherence_double_fenetre ; modèle : double_fenetre, uw_1/uw_2'
resume: Une double fenêtre (deux menuiseries successives) impose depuis le DPE 2.3 de décrire le sous-élément « baie_vitree_double_fenetre » (contrôle bloquant). À ne pas confondre avec une fenêtre en double
  vitrage.
fiabilite: elevee
validation: verifie_source
niveau: etendu
---
## Ce que fait le contrôle officiel
« une baie_vitree est déclarée en double fenetre sans le nouveau sous élément baie_vitree_double_fenetre associé. Ce sous élément est requis à partir du DPE 2.3 » — erreur bloquante.

## Usage
- La confusion « double fenêtre » / « double vitrage » change le sens et est fréquente à l'oral (lexique) : règle `immo:r:double_fenetre_a_confirmer`.
- Le dictionnaire de données ne décrit pas encore la seconde menuiserie (extension prévue) : la consigner en observation.
