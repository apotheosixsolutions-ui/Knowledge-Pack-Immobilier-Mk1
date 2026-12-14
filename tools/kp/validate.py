#!/usr/bin/env python3
"""Validateur complet du Knowledge Pack (hors ligne, déterministe).

    python3 tools/kp/validate.py [--json rapport.json]

Contrôles (chaque section produit des erreurs bloquantes et des avertissements) :
  schemas      schémas de base (niveau A) valides au sens JSON Schema 2020-12
  manifeste    manifeste du pack conforme
  sources      registre conforme ; toute source citée existe ; sources jamais citées (avertissement)
  ontologie    concepts conformes ; parent existant ; pas de cycle ; sélecteurs ADEME non vides ;
               relations : domaines / portées existants
  nomenclatures conformes ; codes uniques
  lexique      termes conformes ; concept, sources et cibles de confusion existants ;
               collisions de formes entre termes (avertissement) ; « observe_terrain » interdit au niveau B
  regles       conformes ; expressions autorisées ; portée et champs existants ; jeux d'essai passants
  champs       dictionnaire conforme ; racines, valeurs, nomenclatures et cibles existantes
  kb           fiches conformes ; concepts, sources et règles citées existants
  corpus       cas conformes ; termes / règles / concepts attendus existants ; relevés attendus valides ;
               indépendance du jeu test (recouvrement de 6-grammes avec dev, lexique, règles, fiches)
  exemples     relevés d'exemple conformes au schéma JSON du relevé
  generes      fichiers générés à jour (schéma de relevé, dictionnaire, build full/compact)
  harvest      fichiers moissonnés présents ; empreintes SHA-256 des copies à l'identique
  ids          identifiants uniques
Code de sortie 0 si aucune erreur bloquante.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kp.io import load_json, load_yaml  # noqa: E402
from kp.pack import ROOT, load_pack  # noqa: E402
from kp.rules import FieldDict, static_check_rule, self_test_rule  # noqa: E402

PACK = ROOT / "packs" / "immobilier"
ID_RE = re.compile(r"\b(?:immo|src):[a-z]+:[a-z0-9_.\-]+|\bsrc:[a-z0-9_.\-]+")


class Report:
    def __init__(self) -> None:
        self.sections: dict[str, dict] = {}
        self.cur = ""

    def section(self, name: str) -> None:
        self.cur = name
        self.sections.setdefault(name, {"erreurs": [], "avertissements": [], "controles": 0})

    def ok(self, n: int = 1) -> None:
        self.sections[self.cur]["controles"] += n

    def err(self, msg: str) -> None:
        self.sections[self.cur]["erreurs"].append(msg)

    def warn(self, msg: str) -> None:
        self.sections[self.cur]["avertissements"].append(msg)

    @property
    def n_err(self) -> int:
        return sum(len(s["erreurs"]) for s in self.sections.values())


def registry():
    import jsonschema  # noqa: F401
    from referencing import Registry, Resource
    reg = Registry()
    schemas = {}
    for f in sorted((ROOT / "core" / "schemas").glob("*.json")):
        s = load_json(f)
        schemas[f.name] = s
        reg = reg.with_resource(s["$id"], Resource.from_contents(s))
    return reg, schemas


def validator(reg, schema):
    import jsonschema
    return jsonschema.Draft202012Validator(schema, registry=reg)


def strip(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_")}


def check_items(rep, items, v, label):
    for it in items:
        for e in v.iter_errors(strip(it)):
            rep.err(f"{label} {it.get('id')} : {'/'.join(map(str, e.path))} {e.message[:160]}")
        rep.ok()


def ngrams(text: str, n: int = 6) -> set[tuple]:
    from kp.normalize import fold
    w = re.findall(r"[a-z0-9]+", fold(text))
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def run(rep: Report, extension: str | None = None) -> None:
    import jsonschema
    reg, schemas = registry()

    rep.section("schemas")
    for name, s in schemas.items():
        try:
            jsonschema.Draft202012Validator.check_schema(s)
            rep.ok()
        except jsonschema.SchemaError as e:
            rep.err(f"{name} : {e.message[:200]}")

    p = load_pack(PACK)
    if extension:
        from kp.pack import ExtensionError, apply_extension
        rep.section("extension")
        em = load_yaml(Path(extension) / "pack.yaml")
        for e in validator(reg, schemas["manifest.schema.json"]).iter_errors(em):
            rep.err(f"{extension}/pack.yaml : {e.message[:200]}")
        try:
            apply_extension(p, extension)
            for s_ in getattr(p, "surcharges", []):
                rep.warn(f"surcharge tracée : {s_['cible']}.{s_['champ']} {s_['avant']!r} → {s_['apres']!r} ({s_['justification']})")
        except ExtensionError as e:
            rep.err(str(e))
        rep.ok()

    rep.section("ids")
    for kind, i in p.duplicates:
        rep.err(f"identifiant en double ({kind}) : {i}")
    rep.ok()

    rep.section("manifeste")
    for e in validator(reg, schemas["manifest.schema.json"]).iter_errors(p.manifest):
        rep.err(f"pack.yaml : {e.message[:200]}")
    rep.ok()

    # ------------------------------------------------------------------ sources
    rep.section("sources")
    check_items(rep, p.sources.values(), validator(reg, schemas["source.schema.json"]), "source")
    cited: set[str] = set()

    def need_src(sid, where):
        cited.add(sid)
        if sid not in p.sources:
            rep.err(f"{where} : source inconnue {sid}")

    # ------------------------------------------------------------------ ontologie
    rep.section("ontologie")
    check_items(rep, p.concepts.values(), validator(reg, schemas["concept.schema.json"]), "concept")
    for cid, c in p.concepts.items():
        par = c.get("est_un")
        if par and par not in p.concepts:
            rep.err(f"{cid} : parent inconnu {par}")
        seen, cur = set(), cid
        while cur:
            if cur in seen:
                rep.err(f"{cid} : cycle dans la hiérarchie")
                break
            seen.add(cur)
            cur = p.concepts.get(cur, {}).get("est_un")
        for s in c.get("sources", []) or []:
            need_src(s["id"], cid)
        for m in c.get("mapping", []) or []:
            if p.official(m["referentiel"]) is None:
                rep.err(f"{cid} : référentiel inconnu {m['referentiel']}")
            elif not (m.get("codes") or p.resolve_selector(m["referentiel"], m.get("selecteur", {}))):
                rep.err(f"{cid} : correspondance {m['referentiel']} vide (sélecteur sans résultat)")
        rep.ok()
    for r in p.relations.values() if isinstance(p.relations, dict) else []:
        for c in (r.get("domaine", []) or []) + (r.get("portee", []) or []):
            if c not in p.concepts:
                rep.err(f"relation {r.get('id')} : concept inconnu {c}")
        rep.ok()

    # ------------------------------------------------------------------ nomenclatures
    rep.section("nomenclatures")
    check_items(rep, p.nomenclatures.values(), validator(reg, schemas["nomenclature.schema.json"]), "nomenclature")
    for nid, n in p.nomenclatures.items():
        codes = [v["code"] for v in n.get("valeurs", [])]
        if len(codes) != len(set(map(str, codes))):
            rep.err(f"{nid} : codes en double")
        for s in n.get("sources", []) or []:
            need_src(s["id"], nid)

    # ------------------------------------------------------------------ lexique
    rep.section("lexique")
    check_items(rep, p.terms.values(), validator(reg, schemas["term.schema.json"]), "terme")
    forms = defaultdict(set)
    for t in p.terms.values():
        if t.get("concept") and t["concept"] not in p.concepts:
            rep.err(f"{t['id']} : concept inconnu {t['concept']}")
        for s in t.get("sources", []) or []:
            need_src(s["id"], t["id"])
        forms[t["terme"]].add(t["id"])
        for key in ("synonymes", "abreviations", "variantes_orthographiques", "variantes_orales", "confusions"):
            for v in t.get(key, []) or []:
                for s in v.get("sources", []) or []:
                    need_src(s["id"], t["id"])
                if v.get("origine") == "observe_terrain" and not (t.get("_extension") or v.get("_extension")):
                    rep.err(f"{t['id']} : origine « observe_terrain » réservée au niveau C (données réelles du cabinet)")
                if key == "confusions":
                    if v.get("cible") and v["cible"] not in p.terms:
                        rep.err(f"{t['id']} : cible de confusion inconnue {v['cible']}")
                elif key != "variantes_orales":
                    forms[v["forme"]].add(t["id"])
    for f, ids in sorted(forms.items()):
        if len(ids) > 1:
            rep.warn(f"forme partagée par plusieurs termes : « {f} » → {sorted(ids)}")

    # ------------------------------------------------------------------ champs
    rep.section("champs")
    fd = FieldDict.load(p)
    raw = load_yaml(PACK / "schemas" / "releve_logement.fields.yaml")
    for e in validator(reg, schemas["fields.schema.json"]).iter_errors(raw):
        rep.err(f"dictionnaire : {'/'.join(map(str, e.path))} {e.message[:160]}")
    for col, spec_col in raw["collections"].items():
        for f, spec in spec_col["champs"].items():
            for c in [spec.get("racine")] + list(spec.get("valeurs", []) or []) + list(spec.get("valeurs_supplementaires", []) or []):
                if c and c not in p.concepts:
                    rep.err(f"{col}.{f} : concept inconnu {c}")
            if spec.get("nomenclature") and p.official(spec["nomenclature"]) is None \
                    and f"immo:n:{spec['nomenclature']}" not in p.nomenclatures:
                rep.err(f"{col}.{f} : nomenclature inconnue {spec['nomenclature']}")
            if spec.get("type") == "ref" and spec.get("cible") not in ("*", *raw["collections"]):
                rep.err(f"{col}.{f} : cible inconnue {spec.get('cible')}")
            for s in spec.get("sources", []) or []:
                need_src(s["id"], f"{col}.{f}")
            ob = spec.get("obligatoire", "non")
            if ob not in ("toujours", "non"):
                from kp.expr import check
                from kp.rules import ENV_NAMES
                try:
                    check(ob, ENV_NAMES)
                except Exception as e:  # noqa: BLE001
                    rep.err(f"{col}.{f} : obligation invalide ({e})")
            rep.ok()

    # ------------------------------------------------------------------ règles
    rep.section("regles")
    vr = validator(reg, schemas["rule.schema.json"])
    for r in p.rules.values():
        errs = [f"{'/'.join(map(str, e.path))} {e.message[:140]}" for e in vr.iter_errors(strip(r))]
        errs += static_check_rule(r)
        for s in r["sources"]:
            need_src(s["id"], r["id"])
        if r["portee"] != "releve" and r["portee"] not in fd.collections:
            errs.append(f"portée inconnue {r['portee']}")
        for c in r.get("champs", []):
            if r["portee"] != "releve" and not fd.spec(r["portee"], c):
                errs.append(f"champ inconnu {c}")
        for cid in re.findall(r"immo:c:[a-z0-9_.\-]+", " ".join(str(r.get(k, "")) for k in ("filtre", "condition"))):
            if cid not in p.concepts:
                errs.append(f"concept inconnu {cid}")
        if not errs:
            errs = self_test_rule(r, p, fd)
        for e in errs:
            rep.err(f"{r['id']} : {e}")
        rep.ok()

    # ------------------------------------------------------------------ kb
    rep.section("kb")
    vk = validator(reg, schemas["kb.schema.json"])
    for e in p.kb.values():
        for x in vk.iter_errors(strip(e)):
            rep.err(f"{e['id']} : {'/'.join(map(str, x.path))} {x.message[:140]}")
        for c in e.get("concepts", []):
            if c not in p.concepts:
                rep.err(f"{e['id']} : concept inconnu {c}")
        for s in e.get("sources", []):
            need_src(s["id"], e["id"])
        for rid in set(re.findall(r"immo:r:[a-z0-9_.*\-]+", e["_corps"])):
            rid = rid.rstrip(".")
            if "*" in rid:            # motif : au moins une règle doit correspondre
                rx = re.compile(re.escape(rid).replace(r"\*", "[a-z0-9_.\\-]+") + "$")
                if not any(rx.match(x) for x in p.rules):
                    rep.err(f"{e['id']} : aucune règle ne correspond au motif {rid}")
                continue
            if not rid.startswith("immo:r:auto") and rid not in p.rules:
                rep.err(f"{e['id']} : règle citée inconnue {rid}")
        rep.ok()

    # ------------------------------------------------------------------ corpus
    rep.section("corpus")
    from kp.evaluate import gold_releve
    vt = validator(reg, schemas["testcase.schema.json"])
    vrel = validator(reg, load_json(PACK / "schemas" / "releve_logement.schema.json"))
    for c in p.testcases.values():
        for x in vt.iter_errors(strip(c)):
            rep.err(f"{c['id']} : {'/'.join(map(str, x.path))} {x.message[:140]}")
        if not c["_fichier"].split("/")[-2] == c["jeu"]:
            rep.err(f"{c['id']} : rangé dans {c['_fichier']} mais déclaré jeu {c['jeu']}")
        for t in c["attendu"]["termes"]:
            if t not in p.terms:
                rep.err(f"{c['id']} : terme attendu inconnu {t}")
        for rid in c["attendu"]["signalements"] + c["attendu"].get("non_signalements", []):
            if not rid.startswith("immo:r:auto.") and rid not in p.rules:
                rep.err(f"{c['id']} : règle inconnue {rid}")
        for cid in set(re.findall(r"immo:c:[a-z0-9_.\-]+", json.dumps(c["attendu"]["objets"]) + json.dumps(c.get("contexte", {})))):
            if cid not in p.concepts:
                rep.err(f"{c['id']} : concept inconnu {cid}")
        try:
            rel = gold_releve(c, fd)
            for x in vrel.iter_errors(rel):
                rep.err(f"{c['id']} : relevé attendu non conforme : {'/'.join(map(str, x.path))} {x.message[:140]}")
        except Exception as e:  # noqa: BLE001
            rep.err(f"{c['id']} : relevé attendu inexploitable ({e})")
        rep.ok()
    # indépendance du jeu test
    ref_grams: dict[tuple, str] = {}
    for c in p.testcases.values():
        if c["jeu"] == "dev":
            for g in ngrams(c["dictee"]):
                ref_grams[g] = c["id"]
    for t in p.terms.values():
        for ex in t.get("exemples", []) or []:
            for g in ngrams(ex["texte"]):
                ref_grams[g] = t["id"]
    for e in p.kb.values():
        for g in ngrams(e["_corps"] + " " + e["resume"]):
            ref_grams.setdefault(g, e["id"])
    for r in p.rules.values():
        for g in ngrams(json.dumps(r.get("tests", {}), ensure_ascii=False) + " " + r["message"]):
            ref_grams.setdefault(g, r["id"])
    for c in p.testcases.values():
        if c["jeu"] != "test":
            continue
        hits = {ref_grams[g] for g in ngrams(c["dictee"]) if g in ref_grams}
        if hits:
            rep.err(f"{c['id']} : recouvrement de 6-grammes avec {sorted(hits)} (fuite possible)")
        rep.ok()
    if not any(c["jeu"] == "test" for c in p.testcases.values()):
        rep.warn("aucun cas de test")

    # ------------------------------------------------------------------ exemples
    rep.section("exemples")
    for f in sorted((PACK / "examples").glob("*.json")):
        d = load_json(f)
        for x in vrel.iter_errors(d):
            rep.err(f"{f.name} : {'/'.join(map(str, x.path))} {x.message[:140]}")
        if (d.get("meta") or {}).get("origine") != "synthetique_test":
            rep.err(f"{f.name} : un exemple du dépôt doit être marqué origine = synthetique_test")
        rep.ok()

    # ------------------------------------------------------------------ sources citées
    rep.section("sources")
    for line in (PACK / "pack.yaml").read_text(encoding="utf-8").splitlines():
        for sid in re.findall(r"src:[a-z0-9_.\-]+", line):
            need_src(sid, "pack.yaml")
    for f in [PACK / "prompts" / "noyau.md"]:
        for sid in set(re.findall(r"src:[a-z0-9_.\-]+", f.read_text(encoding="utf-8"))):
            need_src(sid, f.name)
    web = load_yaml(PACK / "sources" / "harvest_web.yaml")
    harvested = {d["id"] for d in web.get("documents", [])} | {"src:ademe-observatoire-dpe"}
    for sid in sorted(set(p.sources) - cited - harvested):
        rep.warn(f"source jamais citée ni moissonnée : {sid}")
    rep.ok()

    # ------------------------------------------------------------------ générés
    rep.section("generes")
    for script in ("build_schemas.py", "build_pack.py", "build_reports.py"):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "build" / script), "--check"],
                           capture_output=True, text=True, cwd=ROOT)
        if r.returncode != 0:
            rep.err(f"{script} --check : {(r.stdout + r.stderr).strip()[:300]}")
        rep.ok()

    # ------------------------------------------------------------------ harvest
    rep.section("harvest")
    h = PACK / "harvest" / "ademe_observatoire_dpe"
    man = load_json(h / "manifest.json")
    for f in man["derived_files"]:
        if not (h / f).exists():
            rep.err(f"fichier moissonné manquant : {f}")
        rep.ok()
    for f, sha in man["original_files_sha256"].items():
        if (h / f).exists():          # copie à l'identique (les autres sont des conversions)
            got = hashlib.sha256((h / f).read_bytes()).hexdigest()
            if got != sha:
                rep.err(f"{f} : empreinte différente de l'original moissonné")
            rep.ok()
    wm = load_json(PACK / "harvest" / "web" / "manifest.json")
    for d in wm["documents"]:
        if d.get("statut") == "consulte" and d.get("redistribuer_texte"):
            name = d["id"].split(":", 1)[1] + ".txt"
            if not (PACK / "harvest" / "web" / "text" / name).exists():
                rep.warn(f"texte extrait absent pour {d['id']}")
        rep.ok()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="écrire le rapport détaillé dans ce fichier")
    ap.add_argument("-q", action="store_true", help="n'afficher que le résumé")
    ap.add_argument("--extension", help="valider aussi une extension de niveau C (dossier)")
    a = ap.parse_args(argv)
    rep = Report()
    run(rep, a.extension)
    for name, s in rep.sections.items():
        status = "OK " if not s["erreurs"] else "ERR"
        print(f"[{status}] {name:<14} contrôles={s['controles']:<5} erreurs={len(s['erreurs']):<3} avertissements={len(s['avertissements'])}")
        if not a.q:
            for e in s["erreurs"]:
                print(f"      ✗ {e}")
            for w in s["avertissements"][:15]:
                print(f"      ! {w}")
            if len(s["avertissements"]) > 15:
                print(f"      ! … {len(s['avertissements']) - 15} autres avertissements")
    if a.json:
        Path(a.json).write_text(json.dumps(rep.sections, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("VALIDATION :", "réussie" if rep.n_err == 0 else f"{rep.n_err} erreur(s)")
    return 0 if rep.n_err == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
