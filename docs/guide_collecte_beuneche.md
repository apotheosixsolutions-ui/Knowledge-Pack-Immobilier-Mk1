# Guide de collecte — cabinet Beuneche (préparation du niveau C)

Objectif : réunir les éléments **réels** qui permettront de remplacer les hypothèses du pack (variantes
synthétiques, seuils « à valider par un professionnel ») par des connaissances observées, puis de construire
l'extension de niveau C (`extensions/_template/`). Rien n'a été collecté à ce jour : le niveau C est vide.

## 1. Confidentialité (préalable)

- Anonymiser **avant** tout transfert : nom, adresse, référence cadastrale, numéro de lot, téléphone,
  courriel, numéro de DPE, plaques d'immatriculation, visages sur photos.
- Conserver les originaux au cabinet ; ne transmettre que les versions anonymisées.
- Les dictées réelles constituent un corpus **privé** : elles ne sont jamais versionnées dans le dépôt
  public ; seuls des agrégats (fréquences, formes de vocabulaire sans contexte) peuvent l'être.
- Recueillir l'accord des diagnostiqueurs pour l'enregistrement de leur voix.

## 2. Documents à demander

| Document | Usage dans le pack | Priorité |
|---|---|---|
| Fiches ou formulaires de relevé terrain (papier ou tablette), vierges et remplis anonymisés | champs réellement collectés, ordre de saisie, abréviations écrites | haute |
| Rapports DPE anonymisés (10 à 20, maisons et appartements, périodes variées) | vocabulaire des descriptifs, valeurs typiques, justificatifs cités | haute |
| Enregistrements de dictées anonymisés (si la dictée est déjà pratiquée) + transcription | variantes orales et erreurs ASR **réelles** (`observe_terrain`) | haute |
| Exports XML d'un logiciel de DPE anonymisés | correspondance relevé → modèle ADEME, champs par défaut | moyenne |
| Check-lists internes, procédures qualité, notes aux nouveaux diagnostiqueurs | pratiques et contrôles internes → règles du cabinet | moyenne |
| Retours de contrôle (organisme de certification, observatoire ADEME : erreurs bloquantes) | erreurs récurrentes → règles prioritaires | moyenne |
| Glossaire ou abréviations maison | lexique du cabinet | moyenne |
| Photos types annotées (anonymisées) : plaques signalétiques, étiquettes de ballon, VMC | lecture des justificatifs | basse |

## 3. Questions aux diagnostiqueurs

**Vocabulaire**
1. Quels mots ou abréviations utilisez-vous pour : parpaing, brique, isolation intérieure/extérieure,
   double vitrage, volets, VMC, chaudière, ballon ? (Lister les formes propres au cabinet.)
2. Comment dictez-vous une épaisseur, une surface, des dimensions de fenêtre ? (Unité dite ou implicite ?)
3. Comment désignez-vous l'orientation (points cardinaux, « côté rue », « côté jardin ») ?
4. Quels termes vous semblent souvent mal compris par les logiciels ou les assistants ?

**Pratique de relevé**
5. Dans quel ordre parcourez-vous le logement ? Dictez-vous pièce par pièce ou par paroi ?
6. Comment notez-vous qu'une information est inconnue, non vérifiable ou seulement déclarée ?
7. Quels justificatifs obtenez-vous réellement (factures, plaques, notices) et à quelle fréquence ?
8. Comment traitez-vous un isolant non visible ? Pratiquez-vous des sondages ? Dans quels cas ?
9. Quelles valeurs par défaut utilisez-vous le plus, et pourquoi ?

**Erreurs et écarts**
10. Quelles erreurs de saisie ou de relevé reviennent le plus souvent (vous ou vos collègues) ?
11. Quels contrôles de cohérence du logiciel se déclenchent le plus souvent ? Lesquels sont des faux positifs ?
12. Où la méthode (guide, 3CL) diffère-t-elle de ce que vous constatez sur le terrain ?
13. Quelles situations vous obligent à interpréter (vérandas, combles partiellement aménagés,
    PAC hybrides, poêles d'appoint, ECS collective…) ?

**Validation des hypothèses du pack** (voir `reports/incertitudes.md`) : faire relire les règles
`a_valider_par_professionnel` et `hypothese` (seuils de plausibilité, ratio surface / module PV,
plage de conductivité, rattachement « alu » → rupture de pont thermique, « baie vitrée » →
porte-fenêtre coulissante).

## 4. Situations à observer (accompagnement sur le terrain)

- 3 à 5 visites complètes, typologies différentes (maison ancienne en pierre, pavillon 1970-1990,
  appartement en copropriété avec chauffage collectif, logement récent avec PAC).
- Noter : ce qui est dicté vs écrit, les reformulations, les autocorrections, les hésitations, les
  informations données par l'occupant, les éléments non accessibles.
- Chronométrer la collecte par poste (enveloppe, menuiseries, systèmes).
- Relever le bruit ambiant (extérieur, chaufferie) : impact sur l'ASR.

## 5. Ce qui ne peut pas être obtenu sans le cabinet

| Connaissance | Pourquoi seul le cabinet peut la fournir |
|---|---|
| Variantes orales et erreurs ASR réelles | aucune dictée réelle n'est publique |
| Vocabulaire et abréviations maison | usage interne |
| Fréquence réelle des configurations (matériaux, systèmes) dans la zone d'activité | dépend du parc local (les données ADEME ouvertes donnent une tendance, pas la pratique du cabinet) |
| Erreurs récurrentes et faux positifs des contrôles | retour d'expérience |
| Seuils de plausibilité adaptés au parc local | expertise de terrain |
| Ordre et granularité de la dictée | méthode de travail |
| Validation professionnelle des règles et fiches | responsabilité du diagnostiqueur certifié |

## 6. Transformation en niveau C

1. Copier `extensions/_template` en `extensions/beuneche`, fixer `prefixe_id` (ex. `beun`).
2. Enregistrer chaque document reçu comme source (`statut_consultation: consulte`, `niveau_autorite: 5`).
3. Ajouter les formes réelles aux termes du niveau B par `complete:` avec `origine: observe_terrain` et la source.
4. Ajouter les règles propres au cabinet ; ajuster un niveau de règle B uniquement par `surcharges`
   justifiées.
5. Constituer un jeu de test privé de dictées réelles anonymisées et mesurer avec
   `tools/kp/evaluate.py` (avant / après extension).
6. `python3 tools/kp/validate.py --extension extensions/beuneche`.
