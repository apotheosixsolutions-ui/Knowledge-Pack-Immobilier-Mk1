---
id: immo:kb:pac_air_air_climatisation
titre: 'PAC air/air : aussi déclarée en refroidissement'
nature: modele_donnees
concepts:
- immo:c:pac_air_air
- immo:c:systeme_refroidissement
mots_cles:
- PAC air/air
- climatisation réversible
- split
- refroidissement
sources:
- id: src:ademe-observatoire-dpe
  ref: controle_pac_air_air_clim
resume: 'Contrôle bloquant : une PAC air/air déclarée en chauffage doit aussi apparaître comme système de climatisation, « conformément au guide diagnostiqueur DPE ».'
fiabilite: elevee
validation: verifie_source
niveau: noyau
---
## Ce que fait le contrôle officiel
« Il existe un générateur de type PAC air/air déclaré mais aucun système de climatisation associé. Conformément au guide diagnostiqueur DPE toute pompe à chaleur air/air doit être aussi prise en compte comme un générateur de climatisation. » (bloquant)

## Usage
Règle `immo:r:pac_air_air_sans_refroidissement` (niveau « manquant »). Lexique : « clim réversible », « split » désignent souvent une PAC air/air.
