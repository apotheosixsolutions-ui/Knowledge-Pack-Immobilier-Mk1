# Règles de validation — format, langage, sémantique

Les règles sont des **données** (YAML, `packs/immobilier/rules/*.yaml`, schéma `core/schemas/rule.schema.json`).
Elles sont exécutées par un moteur déterministe (`tools/kp/rules.py`), sans modèle de langage. Une
implémentation dans un autre langage (Kotlin, Swift, Rust, C++) est possible à partir de ce document et
des tables pré-calculées de `build/compact/tables.json`.

## 1. Principe : signaler, jamais corriger

Une règle **ne modifie jamais** le relevé (vérifié par `tests/test_rules.py::test_ne_corrige_jamais_les_donnees`).
Elle produit un *signalement* : niveau, message, question à poser, sources. La décision revient au
diagnostiqueur.

## 2. Niveaux de signalement

| Niveau | Sens | Exemple |
|---|---|---|
| `impossibilite` | Physiquement ou réglementairement impossible en l'état | année d'installation postérieure à la visite ; hauteur sous plafond de 50 m |
| `anomalie_probable` | Très probablement une erreur, mais une explication rare existe | PAC déclarée au fioul ; isolation plus ancienne que la construction |
| `inhabituel` | Configuration rare mais possible : à confirmer sans présumer d'erreur | hauteur sous plafond de 5 m ; traitement VIR déclaré sur un simple vitrage |
| `manquant` | Information requise absente (en fin de relevé ou selon le contexte) | PAC air/air sans refroidissement déclaré |
| `ambiguite` | Plusieurs lectures possibles, une question lève le doute | ITI / ITE dicté avec confiance faible ; correction qui change le sens |

Familles (rangement thématique) : `unite`, `coherence_technique`, `contradiction`, `manquant`,
`association_douteuse`, `ambiguite`, `correction_contextuelle`, `provenance`, `reference`.

## 3. Format d'une règle

```yaml
- id: immo:r:simple_vitrage_lame_renseignee      # identifiant stable
  titre: Simple vitrage avec lame de gaz ou épaisseur de lame
  famille: contradiction
  niveau: anomalie_probable
  portee: baies                     # collection évaluée objet par objet, ou « releve » (une fois)
  filtre: "is_a(v('vitrage'), 'immo:c:simple_vitrage')"   # facultatif : objets concernés
  condition: "has('epaisseur_lame') or has('gaz_lame')"   # vraie => signalement
  champs: [vitrage, epaisseur_lame, gaz_lame]             # champs cités dans le signalement
  message: "Baie {id} : un simple vitrage n'a pas de lame."
  suggestion_question: "Baie {id} : simple ou double vitrage ?"
  justification: "Pourquoi la règle existe (lisible par un professionnel)."
  sources: [{id: src:ademe-observatoire-dpe, ref: "enum type_vitrage : variables_interdites"}]
  validation: verifie_source        # verifie_source | a_valider_par_professionnel | hypothese
  tests:                            # obligatoires, exécutés par le validateur
    declenche:        [{objet: {vitrage: immo:c:simple_vitrage, epaisseur_lame: [16, mm]}}]
    ne_declenche_pas: [{objet: {vitrage: immo:c:double_vitrage, epaisseur_lame: [16, mm]}}]
```

`{champ}` dans un message est remplacé par la valeur (libellé du concept, unité comprise) ; `{id}` par
l'identifiant de l'objet. Forme abrégée des jeux d'essai : `20` → `{valeur: 20, statut: renseigne}`,
`[16, mm]` → avec unité.

## 4. Langage d'expression (portable)

Sous-ensemble d'expressions Python **vérifié statiquement** (liste blanche de nœuds AST) :

- littéraux (nombres, chaînes, booléens, `None`), listes, tuples, ensembles ;
- `and`, `or`, `not`, comparaisons (`== != < <= > >= in not in is is not`), `+ - * / // %`,
  expression conditionnelle `a if c else b`, compréhensions et générateurs ;
- appels **uniquement** de fonctions nommées de la table ci-dessous et de
  `len sum min max abs any all round sorted set list`.

Interdits : attributs (`x.y`), indexation (`x[0]`), lambdas, arguments nommés, puissance, noms
commençant par `_`, toute autre fonction. Une règle qui viole ces contraintes est rejetée par le validateur.

### Fonctions disponibles

Objet courant (collection de la portée) :

| Fonction | Résultat |
|---|---|
| `v(f)` | valeur du champ `f` (ou `None`) |
| `has(f)` | `v(f) is not None` |
| `status(f)` | statut (`renseigne`, `inconnu`, `non_renseigne`, `non_applicable`, `contradictoire`, `a_confirmer`) |
| `unit(f)`, `prov(f)`, `canal(f)`, `conf(f)`, `extrait(f)` | métadonnées de la valeur |
| `si(f)` | valeur convertie dans l'unité de référence du dictionnaire (m, m², m³, kW…) ; `None` si l'unité est absente pour une valeur dictée ou incompatible |
| `ref(f)` | objet référencé par le champ de type `ref` |
| `corr_sens(f)` | une correction a changé le sens de la valeur |
| `contient(texte, motif)` | recherche insensible à la casse |

Relevé entier :

| Fonction | Résultat |
|---|---|
| `objs(col)` | liste des objets d'une collection |
| `rv(x, f)`, `rhas(x, f)`, `rsi(x, f)`, `rid(x)`, `rref(x, f)` | mêmes accès sur un objet `x` quelconque |
| `bien(f)`, `bien_si(f)` | champs de l'objet `bien` |
| `annee_ref` | année de la visite (`meta.date_visite`), sinon année de gel du pack |
| `annee_gel` | année de gel des connaissances |

Connaissances du pack :

| Fonction | Résultat | Table portable (`build/compact/tables.json`) |
|---|---|---|
| `is_a(c, parent)` | `c` est `parent` ou un descendant | `concepts.json` (`est_un`) |
| `any_a(c, [p1, p2])` | `is_a` sur une liste | idem |
| `kind_paroi(c)` | `mur`, `plancher_bas`, `plancher_haut` ou `None` | idem |
| `adjacence_autorisee(adj, kind)` | `True` / `False` / `None` (indéterminé) | `adjacences_types_paroi_autorises` |
| `energie_admissible(gen, energie, table)` | idem ; admissible si les codes ADEME s'intersectent | `energies_codes`, `energies_admissibles_codes` |
| `periode_de(annee)` | code de période de construction | `annee_vers_periode` |
| `between(x, a, b)` | `a <= x <= b` (faux si `x` non numérique) | — |
| `nz(x)` | `0` si `x` est `None` | — |

Règle de prudence : une fonction qui ne peut pas conclure renvoie `None` ; les règles sont écrites pour
**ne pas déclencher** sur une indétermination (pas de faux positif par manque d'information).

## 5. Contrôles automatiques (dérivés du dictionnaire de champs)

Sans règle écrite, chaque valeur est contrôlée selon `packs/immobilier/schemas/releve_logement.fields.yaml` :
type, format, unité inconnue ou de mauvaise dimension, **unité absente pour une valeur dictée**, plage
physique (`impossibilite`) et plage plausible (`inhabituel`), concept hors domaine, code absent de la
nomenclature, référence vers un objet inexistant, année future, statut `contradictoire` / `a_confirmer`,
corrections du système ou changeant le sens, provenance « déclarée », champs requis (en fin de relevé).
Identifiants : `immo:r:auto.<nature>` et `immo:r:auto.manquant.<collection>.<champ>`.

En cours de dictée (`fin_releve = false`), les contrôles de complétude ne sont pas appliqués (champs
requis, règles `famille: manquant` de portée `releve`).

## 6. Format d'un signalement

```json
{"regle": "immo:r:energie_incompatible_generateur_chauffage", "niveau": "anomalie_probable",
 "famille": "coherence_technique", "collection": "generateurs_chauffage", "objet": "g1",
 "champs": ["type", "energie"],
 "valeurs": {"energie": {"valeur": "immo:c:fioul", "statut": "renseigne", "provenance": "declare"}},
 "message": "…", "question": "…", "sources": ["src:ademe-observatoire-dpe"]}
```

## 7. Ajouter ou modifier une règle

1. Écrire la règle avec sa source précise (`ref`) et son statut de validation honnête.
2. Écrire au moins un cas `declenche` et un cas `ne_declenche_pas`, dont un cas limite.
3. `python3 tools/kp/validate.py` (schéma, langage, champs, jeux d'essai) puis `python3 -m pytest tests`.
4. Reconstruire : `python3 tools/build/build_pack.py && python3 tools/build/build_reports.py`.
5. Si la règle provient d'un contrôle officiel, mettre à jour la fiche `immo:kb:controles_coherence_officiels`.
