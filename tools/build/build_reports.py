#!/usr/bin/env python3
"""Génère reports/couverture.md à partir du pack (aucun chiffre saisi à la main).

Usage : python3 tools/build/build_reports.py [--check]
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from kp.io import load_json, load_yaml  # noqa: E402
from kp.pack import load_pack  # noqa: E402

PACK = ROOT / "packs" / "immobilier"
OUT = ROOT / "reports" / "couverture.md"


def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(out)


def counter_table(c: Counter, head):
    return table(sorted(c.items(), key=lambda x: (-x[1], str(x[0]))), head)


def build() -> str:
    p = load_pack(PACK)
    fields = load_yaml(PACK / "schemas" / "releve_logement.fields.yaml")
    L = ["# Rapport de couverture — Knowledge Pack Immobilier",
         "",
         f"> Généré par `tools/build/build_reports.py` à partir du pack version {p.manifest['version']} "
         f"(gel des connaissances : {p.manifest['date_gel_connaissances']}). Ne pas modifier à la main.",
         ""]

    # sources
    L += ["## 1. Sources", ""]
    st = Counter(s.get("statut_consultation", "?") for s in p.sources.values())
    L += [counter_table(st, ["Statut de consultation", "Sources"]), ""]
    na = Counter(s.get("niveau_autorite", "?") for s in p.sources.values())
    L += [counter_table(na, ["Niveau d'autorité (1 = texte réglementaire … 5 = rédaction interne)", "Sources"]), ""]
    non = [s for s in p.sources.values() if s.get("statut_consultation") != "consulte"]
    if non:
        L += ["Sources non consultées directement :", ""]
        L += [f"- `{s['id']}` — {s['titre']} ({s.get('statut_consultation')})" for s in non]
        L += [""]

    # ontologie
    L += ["## 2. Ontologie", ""]
    roots = Counter()
    for cid in p.concepts:
        anc = p.ancestors(cid)
        roots[anc[-2] if len(anc) >= 2 else cid] += 1
    mapped = sum(1 for c in p.concepts.values() if c.get("mapping"))
    L += [f"- Concepts : **{len(p.concepts)}** ; reliés à une nomenclature officielle ADEME : **{mapped}**.",
          f"- Types de relations : {len(p.relations)}.", "",
          counter_table(Counter({k: v for k, v in roots.items() if v > 1}), ["Branche (sous `immo:c:entite`)", "Concepts"]), "",
          f"Plus {sum(1 for v in roots.values() if v == 1)} concepts isolés directement sous la racine.", ""]

    # nomenclatures
    L += ["## 3. Nomenclatures", ""]
    off = [n for n in p.nomenclatures if n.startswith("immo:n:ademe.")]
    ter = [n for n in p.nomenclatures if n.startswith("immo:n:terrain.")]
    enum_tables = load_json(PACK / "harvest" / "ademe_observatoire_dpe" / "enum_tables.json")
    n_ademe = len(enum_tables) if isinstance(enum_tables, (dict, list)) else "?"
    used = set()
    for col in fields["collections"].values():
        for f in col["champs"].values():
            if f.get("nomenclature"):
                used.add(f["nomenclature"])
    for c in p.concepts.values():
        for m in c.get("mapping", []) or []:
            used.add(m["referentiel"])
    L += [f"- Tables officielles extraites (modèle ADEME 10.1.0) : **{len(off)}** sur {n_ademe} tables d'énumération du dépôt moissonné.",
          f"- Tables officielles effectivement utilisées (dictionnaire de champs ou correspondances de concepts) : **{len([u for u in used if u.startswith('ademe.')])}**.",
          f"- Nomenclatures de terrain du pack : **{len(ter)}** ({', '.join(sorted(n.split('.', 1)[1] for n in ter))}).", ""]

    # dictionnaire de champs
    L += ["## 4. Schéma du relevé (dictionnaire de champs)", ""]
    rows = []
    tot = tot_ademe = 0
    for name, col in fields["collections"].items():
        n = len(col["champs"])
        a = sum(1 for f in col["champs"].values() if f.get("ademe"))
        req = sum(1 for f in col["champs"].values() if f.get("obligatoire", "non") != "non")
        rows.append((name, n, a, req))
        tot += n
        tot_ademe += a
    L += [table(rows, ["Collection", "Champs", "Correspondance ADEME indiquée", "Obligatoires (toujours ou selon contexte)"]), "",
          f"Total : **{tot}** champs, dont **{tot_ademe}** avec une correspondance indiquée vers le modèle ADEME "
          f"(qui compte {len(load_json(PACK / 'harvest' / 'ademe_observatoire_dpe' / 'modele_donnee_fields.json'))} variables, "
          "dont une grande partie de résultats de calcul hors périmètre).", ""]

    # lexique
    L += ["## 5. Lexique", ""]
    L += [f"- Termes : **{len(p.terms)}** ; mots favorisés pour l'ASR (hotwords) : **{sum(1 for t in p.terms.values() if t.get('hotword'))}**.", ""]
    L += [counter_table(Counter(t.get("niveau") for t in p.terms.values()), ["Niveau", "Termes"]), ""]
    L += [counter_table(Counter(t.get("categorie") for t in p.terms.values()), ["Catégorie", "Termes"]), ""]
    orig = Counter()
    for t in p.terms.values():
        for key in ("synonymes", "abreviations", "variantes_orthographiques", "variantes_orales", "confusions"):
            for v in t.get(key, []) or []:
                orig[(key, v.get("origine"))] += 1
    L += [table([(k, o, n) for (k, o), n in sorted(orig.items())], ["Type de variante", "Origine", "Nombre"]), "",
          "Aucune variante n'a l'origine `observe_terrain` : elle est réservée aux données réelles du cabinet (niveau C).", ""]

    # règles
    L += ["## 6. Règles de validation", ""]
    L += [f"- Règles déclaratives : **{len(p.rules)}**, toutes avec jeux d'essai positifs et négatifs exécutés par le validateur.",
          "- Contrôles automatiques supplémentaires dérivés du dictionnaire (type, unité, plages physique et plausible, "
          "domaine des concepts, codes, références, champs requis, contradictions, corrections, provenance déclarée).", ""]
    L += [counter_table(Counter(r.get("famille") for r in p.rules.values()), ["Famille", "Règles"]), ""]
    L += [counter_table(Counter(r["niveau"] for r in p.rules.values()), ["Niveau de signalement", "Règles"]), ""]
    L += [counter_table(Counter(r.get("validation") for r in p.rules.values()), ["Statut de validation", "Règles"]), ""]
    L += [counter_table(Counter(r["portee"] for r in p.rules.values()), ["Portée", "Règles"]), ""]

    # kb
    L += ["## 7. Base documentaire", ""]
    L += [f"- Fiches : **{len(p.kb)}**.", ""]
    theme = Counter(Path(e["_fichier"]).parent.name for e in p.kb.values())
    L += [counter_table(theme, ["Thème", "Fiches"]), ""]
    L += [table(sorted(Counter(f"{e['fiabilite']} / {e['validation']}" for e in p.kb.values()).items()),
                ["(Fiabilité, validation)", "Fiches"]), ""]

    # corpus
    L += ["## 8. Corpus synthétique", ""]
    jeux = Counter(c["jeu"] for c in p.testcases.values())
    L += [f"- Cas : **{len(p.testcases)}** ({', '.join(f'{k} : {v}' for k, v in sorted(jeux.items()))}). Tous `origine: synthetique_test`.", ""]
    ph = Counter()
    for c in p.testcases.values():
        for x in c["phenomenes"]:
            ph[(x, c["jeu"])] += 1
    names = sorted({x for x, _ in ph})
    L += [table([(x, ph[(x, "dev")], ph[(x, "test")]) for x in names], ["Phénomène", "dev", "test"]), ""]

    # build
    man = ROOT / "build" / "MANIFEST.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))
        L += ["## 9. Distributions", "",
              table([(k, v["octets"], v.get("jetons_estimes", "")) for k, v in m["fichiers"].items()],
                    ["Fichier", "Octets", "Jetons estimés"]), "",
              "Budgets : " + "; ".join(f"{k} = {v['valeur']} (max {v['max']})" for k, v in m["budgets"].items()), ""]

    # hors couverture
    L += ["## 10. Hors couverture (connu)", "",
          "- Collectif (immeuble, parties communes) : seulement les champs de base ; les données d'entrée du DPE collectif (sources consultées) ne sont pas modélisées en détail.",
          "- Coefficients b, Aiu/Aue, ponts thermiques forfaitaires, rendements : non modélisés (calcul hors périmètre) ; seules les données d'entrée relevées le sont.",
          "- Position probable dans le volume chauffé : contrôle officiel non transposé (colonne non extraite).",
          "- Diagnostics autres que le DPE : vocabulaire minimal et fiche de vue d'ensemble uniquement.",
          "- Usage terrain réel (vocabulaire du cabinet, erreurs récurrentes) : non disponible — voir le guide de collecte Beuneche.", ""]
    return "\n".join(L).rstrip() + "\n"


def main() -> int:
    text = build()
    text = re.sub(r"[ \t]+\n", "\n", text)
    if "--check" in sys.argv:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("rapport de couverture à jour" if ok else "rapport de couverture obsolète")
        return 0 if ok else 1
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"écrit : {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
