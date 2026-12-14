#!/usr/bin/env python3
"""Compile le pack en deux distributions autonomes, sans dépendance au code source :

build/full/     version complète (tout le contenu, corps des fiches, nomenclatures officielles, tests)
build/compact/  version embarquée : niveau « noyau » (+ fiches « étendu » en résumé), tables dérivées
                pré-calculées (ancêtres, énergies admissibles, adjacences, périodes, unités) pour qu'un
                moteur de règles portable n'ait pas besoin des nomenclatures complètes.

Sorties déterministes (clés triées, pas d'horodatage) : un même pack donne des octets identiques.
Le fichier build/MANIFEST.json donne tailles, empreintes SHA-256, estimations de jetons et contrôle des budgets.

Usage : python3 tools/build/build_pack.py [--check]
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from kp.io import load_markdown, load_yaml  # noqa: E402
from kp.normalize import hotwords  # noqa: E402
from kp.pack import load_pack  # noqa: E402
from kp.retrieve import estimate_tokens  # noqa: E402

PACK = ROOT / "packs" / "immobilier"
OUT = ROOT / "build"

BUDGETS = {
    "compact_total_octets": 1_000_000,
    "noyau_jetons": 700,
    "contexte_dynamique_jetons": 1200,
}


def clean(o):
    """Retire les clés internes (_fichier, _corps…)."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, list):
        return [clean(x) for x in o]
    return o


def dump(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=None, separators=(",", ":")) + "\n").encode("utf-8")


def rule_concepts(r: dict) -> list[str]:
    txt = " ".join(str(r.get(k, "")) for k in ("filtre", "condition"))
    return sorted(set(re.findall(r"immo:c:[a-z0-9_.\-]+", txt)))


def first_sentence(s: str | None, n: int = 160) -> str | None:
    if not s:
        return None
    s = s.strip().split("\n")[0]
    m = re.match(r"(.+?[.;])(\s|$)", s)
    s = m.group(1).rstrip(".;") if m else s
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def derived_tables(p) -> dict:
    """Tables pré-calculées pour un moteur portable (mêmes résultats que tools/kp/rules.py)."""
    energie_codes = {cid: codes for cid, c in sorted(p.concepts.items())
                     if (codes := p.mapping_codes(c).get("ademe.type_energie"))}
    adm = {}
    for table, key in (("ademe.type_generateur_ch", "chauffage"), ("ademe.type_generateur_ecs", "ecs")):
        for cid in sorted(p.concepts):
            codes = p.admissible_energies(cid, table)
            if codes:
                adm.setdefault(key, {})[cid] = codes
    adj_nom = p.official("ademe.type_adjacence")
    adjacences = {}
    for cid, c in sorted(p.concepts.items()):
        codes = p.mapping_codes(c).get("ademe.type_adjacence")
        if not codes:
            continue
        kinds = set()
        for v in adj_nom["valeurs"]:
            if v["code"] in codes:
                kinds |= set(filter(None, str(v.get("metadonnees", {}).get("type_paroi_autorise", "")).split("|")))
        adjacences[cid] = sorted(kinds)
    periodes = [{"code": v["code"], **{k: v["metadonnees"][k] for k in ("annee_min", "annee_max") if k in v["metadonnees"]}}
                for v in p.nomenclatures["immo:n:terrain.annee_vers_periode"]["valeurs"]]
    unites = {v["code"]: v.get("metadonnees", {}) for v in p.nomenclatures["immo:n:terrain.unites"]["valeurs"]}
    secteurs = [{"code": v["code"], "libelle": v.get("libelle"), **v.get("metadonnees", {})}
                for v in p.nomenclatures["immo:n:terrain.secteur_orientation"]["valeurs"]]
    return {
        "energies_codes": energie_codes,
        "energies_admissibles_codes": adm,
        "regle_energie": "admissible si les codes de l'énergie déclarée intersectent les codes admissibles du générateur ; "
                         "indéterminé (pas de signal) si l'un des deux est inconnu",
        "adjacences_types_paroi_autorises": adjacences,
        "annee_vers_periode": periodes,
        "unites": unites,
        "secteurs_orientation": secteurs,
        "note": "Dérivé des nomenclatures ADEME (modèle 10.1.0) et des nomenclatures de terrain du pack ; voir sources/registry.yaml.",
    }


def build(check: bool = False) -> int:
    p = load_pack(PACK)
    noyau_meta, noyau_txt = load_markdown(PACK / "prompts" / "noyau.md")
    fields = load_yaml(PACK / "schemas" / "releve_logement.fields.yaml")
    schema = json.loads((PACK / "schemas" / "releve_logement.schema.json").read_text(encoding="utf-8"))
    files: dict[str, bytes] = {}

    meta = {"id": p.manifest["id"], "version": p.manifest["version"], "date_gel_connaissances": p.manifest["date_gel_connaissances"],
            "versions_reglementaires": p.manifest["versions_reglementaires"], "langue": p.manifest["langue"]}

    # ------------------------------------------------------------------ full
    full = {
        "meta": meta,
        "sources": clean(p.sources),
        "concepts": clean(p.concepts),
        "relations": clean(p.relations),
        "nomenclatures": clean(p.nomenclatures),
        "termes": clean(p.terms),
        "regles": {k: {**clean(r), "concepts": rule_concepts(r)} for k, r in p.rules.items()},
        "kb": {k: {**clean(e), "corps": e["_corps"]} for k, e in p.kb.items()},
        "champs": fields,
        "tables_derivees": derived_tables(p),
        "noyau": noyau_txt.strip(),
    }
    files["full/pack_complet.json"] = dump(full)
    files["full/releve_logement.schema.json"] = dump(schema)
    files["full/hotwords.txt"] = ("\n".join(hotwords(p.terms)) + "\n").encode("utf-8")
    files["full/noyau.md"] = (noyau_txt.strip() + "\n").encode("utf-8")

    # ------------------------------------------------------------------ compact
    core_terms = [t for t in p.terms.values() if t.get("niveau") == "noyau"]
    lex = []
    for t in sorted(core_terms, key=lambda t: t["id"]):
        e = {"id": t["id"], "terme": t["terme"], "concept": t.get("concept"), "niveau": "noyau"}
        d = first_sentence(p.definition_of_term(t))
        if d:
            e["def"] = d
        for key in ("synonymes", "abreviations", "variantes_orthographiques", "variantes_orales"):
            vs = [{"forme": v["forme"], "origine": v.get("origine")} for v in t.get(key, []) or []]
            if vs:
                e[key] = vs
        cs = [{k: c[k] for k in ("forme", "cible", "risque", "change_sens", "note") if c.get(k) is not None}
              for c in t.get("confusions", []) or [] if c.get("risque") in ("moyen", "eleve") or "«" in c["forme"]]
        if cs:
            e["confusions"] = cs
        lex.append(e)
    needed = {t.get("concept") for t in core_terms} | {c for r in p.rules.values() for c in rule_concepts(r)}
    for col in fields.get("collections", {}).values():
        for f in col.get("champs", {}).values():
            needed |= set(f.get("valeurs", []) or []) | set(f.get("valeurs_supplementaires", []) or [])
            if f.get("racine"):
                needed.add(f["racine"])
    needed.discard(None)
    closure = set()
    for c in needed:
        closure.add(c)
        closure.update(p.ancestors(c))
    concepts = {c: {"label": p.concepts[c].get("label"), "est_un": p.concepts[c].get("est_un")}
                for c in sorted(closure) if c in p.concepts}
    regles = []
    for r in sorted(p.rules.values(), key=lambda r: r["id"]):
        regles.append({k: r[k] for k in ("id", "titre", "famille", "niveau", "portee", "filtre", "condition", "champs",
                                           "message", "suggestion_question", "parametres") if r.get(k) is not None}
                      | {"sources": [s["id"] for s in r["sources"]], "validation": r.get("validation"),
                         "concepts": rule_concepts(r)})
    kb = [{"id": e["id"], "titre": e["titre"], "resume": e["resume"], "concepts": e["concepts"],
           "mots_cles": e.get("mots_cles", []), "niveau": e.get("niveau", "etendu"), "fiabilite": e["fiabilite"],
           "validation": e["validation"], "sources": [s["id"] for s in e["sources"]]}
          for e in sorted(p.kb.values(), key=lambda e: e["id"]) if e.get("niveau", "etendu") in ("noyau", "etendu")]
    files["compact/lexique.json"] = dump(lex)
    files["compact/concepts.json"] = dump(concepts)
    files["compact/regles.json"] = dump(regles)
    files["compact/kb.json"] = dump(kb)
    files["compact/champs.json"] = dump(fields)
    files["compact/tables.json"] = dump(derived_tables(p))
    files["compact/hotwords.txt"] = ("\n".join(hotwords(p.terms, {"noyau"})) + "\n").encode("utf-8")
    files["compact/noyau.md"] = (noyau_txt.strip() + "\n").encode("utf-8")
    files["compact/meta.json"] = dump(meta)

    # ------------------------------------------------------------------ manifeste et budgets
    compact_size = sum(len(b) for k, b in files.items() if k.startswith("compact/"))
    controls = {
        "compact_total_octets": {"valeur": compact_size, "max": BUDGETS["compact_total_octets"]},
        "noyau_jetons": {"valeur": estimate_tokens(noyau_txt.strip()), "max": BUDGETS["noyau_jetons"]},
        "contexte_dynamique_jetons": {"valeur": "borné par retrieve.select_context(budget=...)", "max": BUDGETS["contexte_dynamique_jetons"]},
    }
    for c in controls.values():
        if isinstance(c["valeur"], int):
            c["ok"] = c["valeur"] <= c["max"]
    manifest = {
        "pack": meta,
        "fichiers": {k: {"octets": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                         **({"jetons_estimes": estimate_tokens(b.decode("utf-8"))} if k.startswith("compact/") else {})}
                     for k, b in sorted(files.items())},
        "budgets": controls,
        "comptes": {"concepts": len(p.concepts), "termes": len(p.terms), "termes_noyau": len(core_terms),
                    "regles": len(p.rules), "fiches_kb": len(p.kb), "fiches_kb_compact": len(kb),
                    "nomenclatures": len(p.nomenclatures), "concepts_compact": len(concepts),
                    "hotwords_full": files["full/hotwords.txt"].count(b"\n"), "hotwords_compact": files["compact/hotwords.txt"].count(b"\n")},
        "estimation_jetons": "caractères / 3,5 (français) ; indicatif, dépend du tokeniseur du modèle",
    }
    files["MANIFEST.json"] = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")

    bad = [k for k, c in controls.items() if c.get("ok") is False]
    if check:
        stale = [k for k, b in files.items() if not (OUT / k).exists() or (OUT / k).read_bytes() != b]
        extra = [str(f.relative_to(OUT)) for f in OUT.rglob("*") if f.is_file() and str(f.relative_to(OUT)) not in files]
        if stale or extra or bad:
            print("build obsolète :", stale, "fichiers en trop :", extra, "budgets dépassés :", bad)
            return 1
        print("build à jour ; budgets respectés")
        return 0
    for k, b in files.items():
        f = OUT / k
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b)
    print(json.dumps({"budgets": controls, "comptes": manifest["comptes"]}, ensure_ascii=False, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(build("--check" in sys.argv))
