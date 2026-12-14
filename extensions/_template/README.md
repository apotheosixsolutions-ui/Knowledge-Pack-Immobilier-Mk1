# Gabarit d'extension — niveau C (cabinet)

Ce dossier décrit **le mécanisme** d'extension ; il ne contient aucune connaissance. Le niveau C
n'est pas développé tant que le cabinet n'a pas fourni de données réelles (voir
`docs/guide_collecte_beuneche.md`).

## Utilisation

```bash
cp -r extensions/_template extensions/<cabinet>
# renseigner pack.yaml (id, prefixe_id, etend), puis ajouter sources, termes, règles, fiches
python3 tools/kp/validate.py --extension extensions/<cabinet>
```

## Règles du mécanisme (appliquées par `tools/kp/pack.py:apply_extension`)

| Opération | Moyen | Contrôle |
|---|---|---|
| Ajouter un élément | nouvel identifiant au préfixe de l'extension (`cab:t:…`, `cab:r:…`) | refus d'un identifiant existant ou hors préfixe |
| Compléter un terme / une règle / une fiche du niveau B | élément avec `complete: <id B>` | ajout seulement ; chaque ajout est marqué `_extension` |
| Modifier un élément du niveau B | `surcharges` du manifeste (`cible`, `champ`, `valeur`, `justification`) | justification obligatoire ; trace avant / après |
| Supprimer un élément du niveau B | impossible | — |

Compatibilité : `etend` donne la plage de versions du pack de base ; hors plage, le chargement échoue.
