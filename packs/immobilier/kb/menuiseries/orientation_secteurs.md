---
id: immo:kb:orientation_secteurs
titre: 'Orientation des baies et parois : secteurs de 45°'
nature: methode_terrain
concepts:
- immo:c:orientation
- immo:c:orientation_intermediaire
- immo:c:nord
- immo:c:sud
- immo:c:est
- immo:c:ouest
mots_cles:
- orientation
- nord-est
- sud-ouest
- secteur
- bornes comprises
sources:
- id: src:cerema-dhup-guide-dpe-v3-2024
  ref: p.65
- id: src:mte-arrete-2021-03-31-methodes-annexe1-3cl
  ref: § apports solaires, p.47
resume: 'Quatre orientations : chacune couvre 45° de part et d''autre. Nord : de NE à NO bornes comprises ; Sud : de SE à SO bornes comprises ; Est : de NE à SE bornes exclues ; Ouest : de NO à SO bornes
  exclues. Donc NE et NO → Nord ; SE et SO → Sud.'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que dit la source (guide p.65)
Les orientations « correspondent aux secteurs situés de part et d'autre de ces orientations dans un angle de 45° » :
- l'orientation Nord va du Nord-Est au Nord-Ouest, bornes comprises ;
- l'orientation Sud va du Sud-Est au Sud-Ouest, bornes comprises ;
- l'orientation Est va du Nord-Est au Sud-Est, bornes exclues ;
- l'orientation Ouest va du Nord-Ouest au Sud-Ouest, bornes exclues.

## Usage
- Nomenclature `immo:n:terrain.secteur_orientation` (azimut → orientation, correspondance `ademe.orientation`).
- Une orientation intermédiaire dictée (« nord-est ») se rattache au Nord **par application de la règle** : la valeur reçoit `provenance: deduit` avec l'extrait d'origine ; ce n'est pas une correction silencieuse.
- « est » est aussi le verbe être : ne conclure à une orientation que dans un contexte de paroi ou de baie.
