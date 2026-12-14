# Incertitudes, hypothèses et limites connues

> État au 2026-12-14 (date de gel du pack 0.1.0). Chaque point indique où il se trouve dans le pack et ce
> qui permettrait de le lever. Les éléments marqués `hypothese` ou `a_valider_par_professionnel` ne doivent
> pas être présentés comme des règles officielles.

## 1. Accès aux sources

| Source visée | État | Conséquence | Levée |
|---|---|---|---|
| Légifrance (CCH R. 156-1, décrets 2020-1609 / 1610, arrêté du 19/08/2026) | **inaccessible** : protection anti-robot (Cloudflare). Le contournement a été refusé et n'a pas été tenté à nouveau. | Les textes sont enregistrés `inaccessible` / `reference_indirecte_non_consulte` et ne sont cités qu'à travers les sources consultées qui les reprennent (guide DPE, arrêtés consolidés du ministère, FAQ). | Consultation manuelle, puis mise à jour du registre. |
| data.gouv.fr | inaccessible (tunnel refusé) | Pas de jeu de données via ce portail. | Utiliser data.ademe.fr (accessible). |
| ademe.fr, observatoire-dpe-audit.ademe.fr | inaccessibles (HTTP 403) | Pas de page éditoriale ADEME ; le contenu officiel ADEME est pris dans le dépôt `observatoire-dpe` (gitlab.com) et l'API data.ademe.fr. | Consultation manuelle. |
| Données ouvertes DPE (lignes) | **non téléchargées volontairement** (métadonnées seulement) | Pas de statistiques de fréquence ; pas de données personnelles dans le dépôt. | Hors besoin du pack ; possible pour calibrer des plages plausibles. |

Après passage du réseau en accès complet, les 29 documents web listés dans `sources/harvest_web.yaml` (portail RT-RE
du ministère, Service-Public, France Rénov', data.ademe.fr…) ont tous été consultés (`harvest/web/manifest.json`), ainsi
que le dépôt ADEME `observatoire-dpe` (`harvest/ademe_observatoire_dpe/manifest.json`).

## 2. Écarts entre sources

| Écart | Où | Choix du pack |
|---|---|---|
| Tranches de construction du guide (annexe 1 p.82 : « Avant 1974 ; 1975 à 1977 ; … à partir de 2013 ») ≠ nomenclature ADEME 10.1.0 (« avant 1948 », « 1948-1974 », …, « 2013-2021 », « après 2021 ») | `immo:kb:periodes_construction` | Nomenclature ADEME (plus récente, utilisée par les logiciels) ; écart signalé. |
| Surface habitable : l'arrêté consolidé renvoie à R. 111-2 du CCH, le guide à R. 156-1 (recodification) | `immo:kb:recodification_cch` | Les deux références sont citées ; texte non consulté. |
| Arrêté DPE consolidé daté d'avril 2021 | `src:mte-arrete-2021-03-31-dpe-habitation-consolide` | Restriction notée : modifications ultérieures non reflétées. |
| Diagnostics à la vente : la fiche Service-Public conditionne le DPE d'une maison à une surface de plancher ≥ 50 m² | `immo:kb:diagnostics_vente` | Reproduit tel quel (fiche grand public), fiabilité « moyenne » ; à vérifier dans le texte. |

## 3. Hypothèses de rédaction (règles `hypothese`)

| Règle | Hypothèse | À valider |
|---|---|---|
| `immo:r:resistance_epaisseur_incoherentes` | plage de conductivité λ = e / R ∈ [0,018 ; 0,12] W/(m·K) | plage par famille d'isolant |
| `immo:r:mur_exterieur_non_isole_recent` | mur extérieur non isolé improbable dans un bâti récent | seuil d'année |
| `immo:r:porte_fenetre_trop_basse` | porte-fenêtre < 1,60 m de haut = probable confusion | seuil |
| `immo:r:triple_vitrage_metal_sans_rupture` | association très improbable | fréquence réelle |
| `immo:r:materiaux_anciens_bati_recent` | seuil 1948 pour les matériaux anciens (la méthode ne fixe pas d'année) | retour terrain |

25 autres règles sont `a_valider_par_professionnel` (liste dans `reports/couverture.md` § 6 et dans les
fichiers `rules/*.yaml`) : seuils de plausibilité (puissance individuelle, volume de ballon, surface de
porte, ratio surface PV / module [0,8 ; 2,6] m², etc.) et associations douteuses.

## 4. Hypothèses dans les nomenclatures de terrain

| Élément | Hypothèse |
|---|---|
| `immo:n:terrain.annee_vers_periode` | bornes des périodes supposées **incluses** (ex. 1948 → « 1948-1974 ») ; la nomenclature ADEME ne précise pas les bornes |
| `immo:n:terrain.secteur_orientation` | secteurs de 45° : Nord et Sud bornes incluses, Est et Ouest bornes exclues (méthode 3CL) ; seuil de l'orientation « horizontale » incertain |
| `immo:n:terrain.provenance` → `origine_donnee` ADEME | correspondance établie par le pack (déclaré → aucune correspondance, défaut → codes 1 ou 6) |
| `immo:n:terrain.unites` | facteurs de conversion standard ; le `%` et les degrés d'angle ne sont pas convertis |

## 5. Lexique

- **Aucune variante orale ni confusion n'est observée** : 172 confusions et 64 variantes orales sont
  `synthetique_test` (imaginées). Leur pertinence face à un moteur ASR réel est inconnue.
- 238 synonymes `usage_professionnel_non_source` : usage courant connu, non vérifié dans une source.
- Rattachements à valider : « alu » → menuiserie métallique **avec** rupture (par défaut, et signalé),
  « baie vitrée » → porte-fenêtre coulissante, « VMC » → simple flux, « meulière » (absente de la
  nomenclature ADEME), « ventouse », « aération par les fenêtres ».
- Formes ignorées comme confusions car trop fréquentes (« sur » pour « sud », « air » pour « R »…) :
  elles restent documentées dans le lexique mais ne génèrent pas d'alerte (`CONFUSIONS_IGNOREES`).
- Collision acceptée : « W » (ouest) / « W » (watt), à lever par le contexte.

## 6. Schéma de relevé

- Surfaces de baies et de portes **unitaires** (× `nombre`) alors que le modèle ADEME attend des totaux :
  conversion nécessaire à l'export.
- Épaisseurs en mètres dans le pack (référence), en centimètres dans le modèle ADEME.
- Appareils à effet Joule acceptés comme émetteurs pour porter la surface chauffée (ajout du 2026-12-14,
  révélé par le corpus de test) : rapprochement avec les types d'émission ADEME à affiner.
- Collectif : modélisation sommaire.
- La position probable du générateur dans le volume chauffé (contrôle ADEME) n'est pas transposée.

## 7. Normalisation

- Nombres : couverture du français standard (y compris « dix-neuf cent soixante ») ; pas de prise en
  charge des formes belges et suisses (« septante », « nonante »).
- Une suite de nombres ambiguë (« quatre seize quatre ») donne plusieurs nombres : l'interprétation
  (composition de vitrage) relève du lexique ou du modèle.
- La suppression des répétitions (« vingt euh vingt ») fusionne deux mots identiques consécutifs ; une
  répétition volontaire serait perdue (cas jugé rare).
- Estimation des jetons approximative (caractères / 3,5).

## 8. Évaluation

- Corpus 100 % synthétique, rédigé par le même auteur que le pack : risque de biais favorable malgré la
  séparation dev / test et le contrôle de recouvrement.
- Le jeu test a été corrigé après sa première exécution (erreurs d'attendu et une lacune du schéma) :
  détail et résultats avant / après dans `reports/evaluation_corpus.md`.
- **Aucun modèle de langage n'a été évalué** : le banc est prêt (`tools/kp/evaluate.py`), aucun modèle
  n'était disponible dans l'environnement de la mission.

## 9. Validation professionnelle

Aucune connaissance n'a le statut `valide_professionnel` : aucune relecture par un diagnostiqueur certifié
n'a eu lieu. Voir `docs/guide_collecte_beuneche.md`.
