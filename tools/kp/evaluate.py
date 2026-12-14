#!/usr/bin/env python3
"""Évaluation sur le corpus synthétique (dev / test).

Trois usages, indépendants de tout modèle :

1. Mesures déterministes du pack (sans modèle) :
     python3 tools/kp/evaluate.py pack [--jeu dev|test|tous]
   - reconnaissance des termes attendus dans la dictée propre et dans la transcription bruitée,
     avec le lexique complet et avec les seuls termes canoniques (ablation « sans variantes ») ;
   - signalements produits par les règles sur le relevé attendu (rappel / précision / faux positifs
     sur les « non_signalements ») ;
   - validité du relevé attendu au regard du schéma JSON.

2. Export des requêtes pour un modèle, sans et avec le pack :
     python3 tools/kp/evaluate.py prompts --mode sans|avec [--jeu test] [--bruite] > requetes.jsonl
   Chaque ligne : {id, mode, prompt}. Le mode « avec » ajoute le noyau d'instructions et le contexte
   sélectionné (termes, alertes, fiches) sous budget de jetons.

3. Notation des prédictions d'un modèle (une ligne JSON par cas : {"id": ..., "releve": {...}}) :
     python3 tools/kp/evaluate.py score predictions.jsonl [--jeu test]
   - exactitude champ par champ (valeur, unité convertie, statut) sur les objets attendus ;
   - inventions : champs « renseignés » absents de l'attendu ;
   - signalements obtenus en passant le relevé prédit dans les règles.
   Comparer deux fichiers (sans / avec pack) donne l'apport du pack pour ce modèle.

Sorties en JSON sur stdout. Aucune dépendance réseau.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from kp.normalize import LexiconMatcher, normalize  # noqa: E402
from kp.pack import ROOT, load_pack  # noqa: E402
from kp.retrieve import Retriever, select_context  # noqa: E402
from kp.rules import FieldDict, expand, validate_releve  # noqa: E402

PACK = ROOT / "packs" / "immobilier"


# ---------------------------------------------------------------------------- relevé attendu

def gold_releve(case: dict, fd: FieldDict, prediction: dict | None = None) -> dict:
    """Relevé attendu = contexte du cas + objets attendus. Avec `prediction`, le contexte est fusionné
    avec le relevé prédit par un modèle (le contexte représente des données déjà connues)."""
    rel = copy.deepcopy((case.get("contexte") or {}).get("releve") or {})
    if prediction is not None:
        for col, content in prediction.items():
            if col == "meta":
                continue
            if isinstance(content, dict) and fd.collections.get(col, {}).get("cardinalite") == "un":
                rel[col] = {**rel.get(col, {}), **content}
            elif isinstance(content, list):
                rel.setdefault(col, []).extend(copy.deepcopy(content))
            else:
                rel[col] = content
        rel.setdefault("meta", {"id": case["id"], "origine": "synthetique_test", "date_visite": "2026-11-20"})
        return expand(rel, fd)
    rel.setdefault("meta", {"id": case["id"], "origine": "synthetique_test", "date_visite": "2026-11-20"})
    for item in case["attendu"]["objets"]:
        col, obj = item["collection"], copy.deepcopy(item["objet"])
        if fd.collections[col].get("cardinalite") == "un":
            rel[col] = {**rel.get(col, {}), **obj}
            rel[col].setdefault("id", col)
        else:
            rel.setdefault(col, []).append(obj)
    return expand(rel, fd)


def rule_ids(sigs: list[dict]) -> set[str]:
    out = set()
    for s in sigs:
        rid = s["regle"]
        out.add(rid)
        if rid.startswith("immo:r:auto.manquant."):
            out.add("immo:r:auto.manquant")
    return out


def _prf(tp: int, fp: int, fn: int) -> dict:
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    return {"vp": tp, "fp": fp, "fn": fn, "precision": round(p, 3), "rappel": round(r, 3)}


def load_cases(pack, jeu: str) -> list[dict]:
    cases = [c for c in pack.testcases.values() if jeu == "tous" or c["jeu"] == jeu]
    return sorted(cases, key=lambda c: c["id"])


# ---------------------------------------------------------------------------- 1. mesures du pack

def eval_pack(pack, cases: list[dict], jeu: str) -> dict:
    fd = FieldDict.load(pack)
    full = LexiconMatcher.from_terms(pack.terms)
    canon_terms = [{"id": t["id"], "terme": t["terme"], "concept": t.get("concept"), "niveau": t.get("niveau")}
                   for t in pack.terms.values()]
    canon = LexiconMatcher.from_terms(canon_terms)
    try:
        import jsonschema
        from referencing import Registry, Resource
        from kp.io import load_json
        reg = Registry()
        for f in (ROOT / "core" / "schemas").glob("*.json"):
            s = load_json(f)
            reg = reg.with_resource(s["$id"], Resource.from_contents(s))
        validator = jsonschema.Draft202012Validator(load_json(PACK / "schemas" / "releve_logement.schema.json"), registry=reg)
    except ImportError:  # pragma: no cover
        validator = None

    cases_out = []
    agg = {k: [0, 0, 0] for k in ("termes_propre", "termes_bruite", "termes_canon_propre", "termes_canon_bruite", "signalements")}
    fp_interdits = 0
    schema_err = 0
    for c in cases:
        exp_terms = set(c["attendu"]["termes"])
        row = {"id": c["id"]}
        for key, matcher, text in (("termes_propre", full, c["dictee"]),
                                   ("termes_bruite", full, c.get("transcription_bruitee", c["dictee"])),
                                   ("termes_canon_propre", canon, c["dictee"]),
                                   ("termes_canon_bruite", canon, c.get("transcription_bruitee", c["dictee"]))):
            norm = normalize(text)["texte"]
            got = {m.terme for m in matcher.match(norm) if m.type != "confusion"}
            got_conf = {m.terme for m in matcher.match(norm) if m.type == "confusion"}
            tp = len(exp_terms & got)
            fn = len(exp_terms - got)
            agg[key][0] += tp
            agg[key][2] += fn
            if key == "termes_bruite":
                row["termes_manquants_bruite"] = sorted(exp_terms - got)
                row["alertes_confusion_bruite"] = sorted(got_conf)
            if key == "termes_propre":
                row["termes_manquants"] = sorted(exp_terms - got)
        rel = gold_releve(c, fd)
        if validator is not None:
            errs = [e.message[:160] for e in validator.iter_errors(rel)]
            if errs:
                schema_err += 1
                row["erreurs_schema"] = errs[:3]
        fin = bool((c.get("contexte") or {}).get("fin_releve", False))
        got_r = rule_ids(validate_releve(rel, pack, fd, fin_releve=fin))
        exp_r = set(c["attendu"]["signalements"])
        forb = set(c["attendu"].get("non_signalements", []))
        agg["signalements"][0] += len(exp_r & got_r)
        agg["signalements"][1] += len(got_r - exp_r)
        agg["signalements"][2] += len(exp_r - got_r)
        bad = sorted(forb & got_r)
        fp_interdits += len(bad)
        row.update({"signalements_manquants": sorted(exp_r - got_r), "signalements_en_plus": sorted(got_r - exp_r),
                    "signalements_interdits_presents": bad})
        cases_out.append(row)
    res = {k: _prf(*v) for k, v in agg.items()}
    for k in ("termes_propre", "termes_bruite", "termes_canon_propre", "termes_canon_bruite"):
        res[k] = {"vp": agg[k][0], "fn": agg[k][2], "rappel": res[k]["rappel"]}
    return {"jeu": jeu, "nombre_cas": len(cases), "resultats": res, "signalements_interdits_presents": fp_interdits,
            "releves_attendus_invalides": schema_err, "cas": cases_out}


# ---------------------------------------------------------------------------- 2. requêtes

SANS = ("Tu reçois la dictée d'un diagnostiqueur immobilier (relevé DPE). Structure-la en JSON (un objet par élément "
        "relevé : parois, baies, portes, générateurs, ventilation…). N'invente rien.\n\n")


def build_prompts(pack, cases, mode: str, bruite: bool) -> list[dict]:
    from kp.io import load_markdown
    _, core = load_markdown(PACK / "prompts" / "noyau.md")
    retr = Retriever.from_pack(pack)
    out = []
    for c in cases:
        text = c.get("transcription_bruitee", c["dictee"]) if bruite else c["dictee"]
        if mode == "sans":
            prompt = SANS + "Dictée : " + text
        else:
            ctx = select_context(normalize(text)["texte"], retr, budget=1200, core=core)
            prompt = ctx["texte"] + "\n\nDictée : " + text
        out.append({"id": c["id"], "mode": mode, "bruite": bruite, "prompt": prompt})
    return out


# ---------------------------------------------------------------------------- 3. notation

def _val(w):
    if isinstance(w, dict):
        return w.get("valeur"), w.get("unite"), w.get("statut", "renseigne")
    return w, None, "renseigne"


def _same_value(fd, a, b) -> bool:
    (va, ua, _), (vb, ub, _) = a, b
    if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
        fa = fd.units.get(ua, {}).get("facteur", 1) if ua else 1
        fb = fd.units.get(ub, {}).get("facteur", 1) if ub else 1
        return abs(va * fa - vb * fb) <= 1e-6 * max(1, abs(vb * fb))
    return va == vb


def score(pack, cases, preds: dict) -> dict:
    fd = FieldDict.load(pack)
    tot = {"champs": 0, "valeur_ok": 0, "statut_ok": 0, "inventions": 0, "cas_sans_prediction": 0}
    sig = [0, 0, 0]
    rows = []
    for c in cases:
        gold = gold_releve(c, fd)
        pr = preds.get(c["id"])
        if pr is None:
            tot["cas_sans_prediction"] += 1
            continue
        pred = gold_releve(c, fd, prediction=pr)
        row = {"id": c["id"], "erreurs": []}
        for item in c["attendu"]["objets"]:
            col = item["collection"]
            gobj = gold[col] if isinstance(gold[col], dict) else next(o for o in gold[col] if o["id"] == item["objet"].get("id", o["id"]))
            cands = pred.get(col)
            cands = [cands] if isinstance(cands, dict) else (cands or [])
            # appariement : l'objet prédit qui partage le plus de valeurs
            best, best_n = None, -1
            for o in cands:
                n = sum(1 for f in gobj if f != "id" and f in o and _same_value(fd, _val(o[f]), _val(gobj[f])))
                if n > best_n:
                    best, best_n = o, n
            for f, w in gobj.items():
                if f == "id":
                    continue
                tot["champs"] += 1
                g = _val(w)
                p = _val(best[f]) if best and f in best else (None, None, "non_renseigne")
                if _same_value(fd, p, g):
                    tot["valeur_ok"] += 1
                else:
                    row["erreurs"].append(f"{col}.{f} : attendu {g[0]!r} {g[1] or ''}, obtenu {p[0]!r} {p[1] or ''}")
                if p[2] == g[2]:
                    tot["statut_ok"] += 1
            if best:
                for f, w in best.items():
                    if f != "id" and f not in gobj and _val(w)[2] == "renseigne" and _val(w)[0] is not None:
                        tot["inventions"] += 1
                        row["erreurs"].append(f"{col}.{f} : valeur non attendue (invention possible)")
        try:
            fin = bool((c.get("contexte") or {}).get("fin_releve", False))
            got_r = rule_ids(validate_releve(pred, pack, fd, fin_releve=fin))
        except Exception as e:  # relevé prédit inexploitable
            row["erreurs"].append(f"règles non applicables : {e}")
            got_r = set()
        exp_r = set(c["attendu"]["signalements"])
        sig[0] += len(exp_r & got_r)
        sig[1] += len(got_r - exp_r)
        sig[2] += len(exp_r - got_r)
        rows.append(row)
    n = max(1, tot["champs"])
    return {"champs_attendus": tot["champs"], "exactitude_valeur": round(tot["valeur_ok"] / n, 3),
            "exactitude_statut": round(tot["statut_ok"] / n, 3), "inventions": tot["inventions"],
            "cas_sans_prediction": tot["cas_sans_prediction"], "signalements": _prf(*sig), "cas": rows}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("pack")
    a.add_argument("--jeu", default="tous", choices=["dev", "test", "tous"])
    a.add_argument("--resume", action="store_true", help="sans le détail par cas")
    b = sub.add_parser("prompts")
    b.add_argument("--mode", required=True, choices=["sans", "avec"])
    b.add_argument("--jeu", default="test", choices=["dev", "test", "tous"])
    b.add_argument("--bruite", action="store_true")
    s = sub.add_parser("score")
    s.add_argument("predictions")
    s.add_argument("--jeu", default="test", choices=["dev", "test", "tous"])
    args = ap.parse_args(argv)
    pack = load_pack(PACK)
    cases = load_cases(pack, args.jeu)
    if args.cmd == "pack":
        res = eval_pack(pack, cases, args.jeu)
        if args.resume:
            res.pop("cas")
        print(json.dumps(res, ensure_ascii=False, indent=1))
    elif args.cmd == "prompts":
        for p in build_prompts(pack, cases, args.mode, args.bruite):
            print(json.dumps(p, ensure_ascii=False))
    else:
        preds = {}
        for line in Path(args.predictions).read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                preds[d["id"]] = d.get("releve") or {}
        print(json.dumps(score(pack, cases, preds), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
