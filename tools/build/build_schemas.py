"""Génère, à partir du dictionnaire de données (*.fields.yaml) :
- le schéma JSON du relevé (packs/<pack>/schemas/<nom>.schema.json) ;
- le dictionnaire lisible (docs/generated/dictionnaire_donnees.md).

Usage : python3 tools/build/build_schemas.py [--check]
--check : échoue si les fichiers générés ne sont pas à jour (utilisé par le validateur).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kp.io import ROOT, load_yaml  # noqa: E402
from tools.kp.pack import load_pack  # noqa: E402

PACK = ROOT / "packs" / "immobilier"
FIELDS = PACK / "schemas" / "releve_logement.fields.yaml"
OUT_SCHEMA = PACK / "schemas" / "releve_logement.schema.json"
OUT_DOC = ROOT / "docs" / "generated" / "dictionnaire_donnees.md"

VALUE_TYPES = {
    "nombre": {"type": ["number", "null"]},
    "entier": {"type": ["integer", "null"]},
    "annee": {"type": ["integer", "null"]},
    "texte": {"type": ["string", "null"]},
    "booleen": {"type": ["boolean", "null"]},
    "concept": {"type": ["string", "null"], "pattern": "^[a-z][a-z0-9]*:c:[a-z0-9_.\\-]+$"},
    "code": {"type": ["integer", "string", "null"]},
    "ref": {"type": ["string", "null"]},
}


def field_schema(spec: dict, pack) -> dict:
    val = dict(VALUE_TYPES[spec["type"]])
    if spec["type"] == "code":
        nom = pack.official(spec["nomenclature"])
        if nom:
            val["enum"] = [v["code"] for v in nom["valeurs"]] + [None]
            val.pop("type")
    if spec["type"] == "texte" and spec.get("motif"):
        val = {"anyOf": [{"type": "null"}, {"type": "string", "pattern": spec["motif"]}]}
    return {"allOf": [{"$ref": "urn:kp:core:valeur"}, {"properties": {"valeur": val}}],
            "description": spec["label"] + (f" — {spec['note']}" if spec.get("note") else "")}


def build_schema(fd: dict, pack) -> dict:
    props = {"meta": {
        "type": "object", "additionalProperties": False,
        "properties": {"id": {"type": "string"}, "schema": {"type": "string"}, "version_pack": {"type": "string"},
                       "date_visite": {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"},
                       "langue": {"type": "string"}, "origine": {"enum": ["reel_anonymise", "synthetique_test"]}},
    }}
    for col, c in fd["collections"].items():
        obj = {"type": "object", "additionalProperties": False, "required": ["id"],
               "properties": {"id": {"type": "string", "pattern": "^[A-Za-z0-9_.#\\-]+$"}}, "description": c["label"]}
        for f, spec in c["champs"].items():
            obj["properties"][f] = field_schema(spec, pack)
        props[col] = obj if c["cardinalite"] == "un" else {"type": "array", "items": obj, "description": c["label"]}
    return {"$schema": "https://json-schema.org/draft/2020-12/schema",
            "$id": "urn:kp:immobilier:releve_logement",
            "title": fd["titre"],
            "description": f"GÉNÉRÉ par tools/build/build_schemas.py depuis {FIELDS.relative_to(ROOT)} (version {fd['version']}). Ne pas modifier.",
            "type": "object", "additionalProperties": False, "properties": props}


def build_doc(fd: dict, pack) -> str:
    L = [f"# Dictionnaire de données — {fd['titre']}", "",
         f"> Généré par `tools/build/build_schemas.py` depuis `{FIELDS.relative_to(ROOT)}` (version {fd['version']}). Ne pas modifier à la main.",
         "", "Chaque champ est une **valeur enveloppée** (`urn:kp:core:valeur`) : valeur, unité, provenance, canal, statut, confiance, extrait, alternatives, corrections.",
         "Colonne « Obligatoire » : `toujours`, `non`, ou condition contextuelle (langage des règles). « Plage » : physique (au-delà = impossibilité) / plausible (au-delà = inhabituel), dans l'unité de référence.",
         ""]
    for col, c in fd["collections"].items():
        L += [f"## `{col}` — {c['label']} ({'objet unique' if c['cardinalite'] == 'un' else 'collection'})", ""]
        if c.get("ademe"):
            L += [f"Correspondance ADEME indicative : `{c['ademe']}`", ""]
        L += ["| Champ | Libellé | Type / domaine | Unité | Plage | Obligatoire | ADEME |", "|---|---|---|---|---|---|---|"]
        for f, s in c["champs"].items():
            if s["type"] == "concept":
                dom = f"concept ⊂ `{s['racine']}`" + (f" parmi {', '.join('`' + v.split(':')[-1] + '`' for v in s['valeurs'])}" if s.get("valeurs") else "")
            elif s["type"] == "code":
                dom = f"code `{s['nomenclature']}`"
            elif s["type"] == "ref":
                dom = f"réf. → `{s['cible']}`"
            else:
                dom = s["type"]
            plage = ""
            if s.get("plage_physique"):
                plage = f"{s['plage_physique']}" + (f" / {s['plage_plausible']}" if s.get("plage_plausible") else "")
            ob = s["obligatoire"] if s["obligatoire"] in ("toujours", "non") else f"si `{s['obligatoire']}`"
            L.append(f"| `{f}` | {s['label']} | {dom} | {s.get('unite', '')} | {plage} | {ob} | {('`' + s['ademe'] + '`') if s.get('ademe') else ''} |")
        L.append("")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    fd = load_yaml(FIELDS)
    pack = load_pack(PACK)
    schema = json.dumps(build_schema(fd, pack), ensure_ascii=False, indent=1) + "\n"
    doc = build_doc(fd, pack)
    if a.check:
        ok = OUT_SCHEMA.exists() and OUT_SCHEMA.read_text(encoding="utf-8") == schema \
            and OUT_DOC.exists() and OUT_DOC.read_text(encoding="utf-8") == doc
        print("schémas générés à jour" if ok else "schémas générés PÉRIMÉS : relancer tools/build/build_schemas.py")
        return 0 if ok else 1
    OUT_SCHEMA.write_text(schema, encoding="utf-8")
    OUT_DOC.parent.mkdir(parents=True, exist_ok=True)
    OUT_DOC.write_text(doc, encoding="utf-8")
    print(f"écrit : {OUT_SCHEMA.relative_to(ROOT)}, {OUT_DOC.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
