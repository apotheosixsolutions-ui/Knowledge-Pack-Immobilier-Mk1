#!/usr/bin/env python3
"""HARVEST — extraction reproductible du dépôt officiel ADEME/CSTB « observatoire-dpe ».

Source : https://gitlab.com/observatoire-dpe/observatoire-dpe (Licence Ouverte 2.0 / Etalab).

Usage :
    git clone --depth 1 https://gitlab.com/observatoire-dpe/observatoire-dpe.git /chemin/clone
    python3 tools/harvest/harvest_ademe_observatoire.py /chemin/clone

Le script n'interprète rien : il copie et convertit en JSON les fichiers utiles
(énumérateurs, tables d'énumérateurs avec leurs métadonnées, dictionnaire des champs,
table Umur0 qui documente les épaisseurs par matériau, guide du modèle de données),
calcule leurs empreintes SHA-256 et note le commit consulté.
Toute interprétation est faite plus tard (étape REFINE / STRUCTURE).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "packs" / "immobilier" / "harvest" / "ademe_observatoire_dpe"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def clean(v):
    if isinstance(v, (dt.datetime, dt.date)):
        return v.isoformat()
    if isinstance(v, str):
        v = v.strip()
        return v if v else None
    return v


def sheet_to_records(ws):
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    header = [str(h).strip() if h is not None else None for h in rows[0]]
    out = []
    for r in rows[1:]:
        if r is None or all(c is None for c in r):
            continue
        rec = {}
        for h, c in zip(header, r):
            if h is None:
                continue
            c = clean(c)
            if c is not None:
                rec[h] = c
        if rec:
            out.append(rec)
    return out


def main(clone: Path) -> None:
    import openpyxl  # dépendance de l'outil de collecte uniquement

    mdd = clone / "modele_donnee"
    OUT.mkdir(parents=True, exist_ok=True)

    commit = subprocess.run(["git", "-C", str(clone), "log", "-1", "--format=%H|%cI"],
                            capture_output=True, text=True, check=True).stdout.strip().split("|")

    files_in = {
        "enums.json": mdd / "enums.json",
        "enum_tables.xlsx": mdd / "enum_tables.xlsx",
        "modele_donnee.xlsx": mdd / "modele_donnee.xlsx",
        "valeur_tables.xlsx": mdd / "valeur_tables.xlsx",
        "document_guide_modele_donnee_DPE.docx": mdd / "document_guide_modele_donnee_DPE.docx",
        "versions.yml": clone / "versions.yml",
        "LICENCE.md": clone / "LICENCE.md",
        "controle_coherence.py": clone / "svc_controle_coherence" / "controle_coherence" / "controle_coherence.py",
    }

    # 1. copies brutes (petits fichiers texte)
    shutil.copy(files_in["enums.json"], OUT / "enums.json")
    shutil.copy(files_in["versions.yml"], OUT / "versions.yml")
    shutil.copy(files_in["LICENCE.md"], OUT / "LICENCE.md")

    # 2. tables d'énumérateurs avec métadonnées (valeurs calculées des formules)
    wb = openpyxl.load_workbook(files_in["enum_tables.xlsx"], read_only=True, data_only=True)
    enum_tables = {ws.title: sheet_to_records(ws) for ws in wb.worksheets if ws.title != "index"}
    (OUT / "enum_tables.json").write_text(json.dumps(enum_tables, ensure_ascii=False, indent=1), encoding="utf-8")

    # 3. dictionnaire des champs du modèle de données
    wb = openpyxl.load_workbook(files_in["modele_donnee.xlsx"], read_only=True, data_only=True)
    fields = sheet_to_records(wb["modele"])
    # propagation des thématiques (cellules fusionnées laissées vides)
    last = {}
    for rec in fields:
        for k in ("grande_thematique", "thematique", "sous_thematique", "donnees_sous_jacentes"):
            if k in rec:
                last[k] = rec[k]
            elif k in last:
                rec[k] = last[k]
    (OUT / "modele_donnee_fields.json").write_text(json.dumps(fields, ensure_ascii=False, indent=1), encoding="utf-8")

    # 4. table Umur0 (épaisseurs documentées par matériau de mur)
    wb = openpyxl.load_workbook(files_in["valeur_tables.xlsx"], read_only=True, data_only=True)
    keep = ["umur0", "uvue", "debits_ventilation", "q4pa_conv"]
    vt = {name: sheet_to_records(wb[name]) for name in keep}
    (OUT / "valeur_tables_extrait.json").write_text(json.dumps(vt, ensure_ascii=False, indent=1), encoding="utf-8")

    # 5. guide du modèle de données (texte brut)
    import docx
    d = docx.Document(files_in["document_guide_modele_donnee_DPE.docx"])
    paras = [p.text for p in d.paragraphs if p.text.strip()]
    (OUT / "guide_modele_donnee_DPE.txt").write_text("\n".join(paras), encoding="utf-8")

    manifest = {
        "source_id": "src:ademe-observatoire-dpe",
        "repository": "https://gitlab.com/observatoire-dpe/observatoire-dpe",
        "commit": commit[0],
        "commit_date": commit[1],
        "harvested_at": dt.date.today().isoformat(),
        "licence": "Licence Ouverte 2.0 (Etalab) — attribution requise : « ADEME / Observatoire DPE, dépôt observatoire-dpe, commit "
                   + commit[0][:10] + " »",
        "original_files_sha256": {k: sha256(v) for k, v in files_in.items()},
        "derived_files": sorted(p.name for p in OUT.iterdir() if p.name != "manifest.json"),
        "note": "Fichiers dérivés par conversion mécanique (xlsx/docx -> json/txt). Aucune donnée modifiée.",
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Harvest OK -> {OUT} (commit {commit[0][:10]})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]).resolve())
