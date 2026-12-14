#!/usr/bin/env python3
"""HARVEST — collecte reproductible des documents web officiels.

Lit packs/immobilier/sources/harvest_web.yaml, télécharge chaque document,
calcule son SHA-256, en extrait le texte (PDF via pypdf, HTML via nettoyage simple)
et écrit :
  packs/immobilier/harvest/web/manifest.json      (toujours : URL, date, taille, SHA-256, statut HTTP)
  packs/immobilier/harvest/web/text/<id>.txt      (seulement si redistribuer_texte: true)

Les binaires (PDF) ne sont pas versionnés : ils sont re-téléchargeables et vérifiables par empreinte.
Usage : python3 tools/harvest/harvest_web_sources.py [--cache DIR]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import io
import json
import re
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "packs" / "immobilier" / "sources" / "harvest_web.yaml"
OUT = ROOT / "packs" / "immobilier" / "harvest" / "web"
UA = "KnowledgePackHarvester/0.1 (usage documentaire, respect des licences)"


def fetch(url: str, cache: Path | None) -> tuple[int, bytes, str]:
    name = hashlib.sha1(url.encode()).hexdigest()
    if cache:
        p = cache / name
        if p.exists():
            meta = json.loads((cache / (name + ".json")).read_text())
            return meta["status"], p.read_bytes(), meta["ctype"]
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        data, status, ctype = r.read(), r.status, r.headers.get("Content-Type", "")
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        (cache / name).write_bytes(data)
        (cache / (name + ".json")).write_text(json.dumps({"status": status, "ctype": ctype}))
    return status, data, ctype


def pdf_text(data: bytes) -> tuple[str, int]:
    import pypdf
    r = pypdf.PdfReader(io.BytesIO(data))
    parts = [f"\n=== PAGE {i} ===\n" + (p.extract_text() or "") for i, p in enumerate(r.pages, 1)]
    return "".join(parts), len(r.pages)


def html_text(data: bytes) -> str:
    t = data.decode("utf-8", errors="ignore")
    title = re.search(r"<title>(.*?)</title>", t, re.S)
    t = re.sub(r"<(script|style|nav|footer|header)\b.*?</\1>", "", t, flags=re.S | re.I)
    t = re.sub(r"<(br|p|li|h\d|tr|div)\b[^>]*>", "\n", t, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"[ \t\xa0]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return "TITLE: " + (html.unescape(title.group(1).strip()) if title else "") + "\n" + t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=None)
    args = ap.parse_args()
    docs = yaml.safe_load(LIST.read_text(encoding="utf-8"))["documents"]
    (OUT / "text").mkdir(parents=True, exist_ok=True)
    manifest = {"harvested_at": dt.date.today().isoformat(), "documents": []}
    for d in docs:
        entry = {"id": d["id"], "url": d["url"], "redistribuer_texte": d["redistribuer_texte"]}
        try:
            status, data, ctype = fetch(d["url"], args.cache)
            entry.update(http_status=status, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                         content_type=ctype.split(";")[0])
            if data[:4] == b"%PDF":
                text, pages = pdf_text(data)
                entry["pages"] = pages
            elif "json" in ctype:
                text = json.dumps(json.loads(data), ensure_ascii=False, indent=1)
            else:
                text = html_text(data)
            entry["text_chars"] = len(text)
            if d["redistribuer_texte"]:
                (OUT / "text" / (d["id"].split(":", 1)[1] + ".txt")).write_text(text, encoding="utf-8")
            entry["statut"] = "consulte"
        except Exception as e:  # noqa: BLE001 — on documente l'échec, on continue
            entry.update(statut="inaccessible", erreur=f"{type(e).__name__}: {e}"[:300])
        manifest["documents"].append(entry)
        print(entry["statut"], entry["id"], entry.get("bytes", ""))
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
