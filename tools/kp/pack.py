"""Chargement d'un pack (niveau B) et de ses extensions (niveau C) en mémoire.

Le Pack expose des index par identifiant ; il résout les sélecteurs de correspondance ADEME
et l'héritage des définitions (terme -> concept). Aucune écriture.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .io import ROOT, items, load_any, load_markdown, load_yaml


@dataclass
class Pack:
    root: Path
    manifest: dict
    sources: dict[str, dict] = field(default_factory=dict)
    concepts: dict[str, dict] = field(default_factory=dict)
    relations: dict[str, dict] = field(default_factory=dict)
    nomenclatures: dict[str, dict] = field(default_factory=dict)
    terms: dict[str, dict] = field(default_factory=dict)
    rules: dict[str, dict] = field(default_factory=dict)
    kb: dict[str, dict] = field(default_factory=dict)
    testcases: dict[str, dict] = field(default_factory=dict)
    duplicates: list[tuple[str, str]] = field(default_factory=list)

    # ------------------------------------------------------------------ helpers
    def _put(self, index: dict, it: dict, kind: str) -> None:
        if it["id"] in index:
            self.duplicates.append((kind, it["id"]))
        index[it["id"]] = it

    def ancestors(self, cid: str) -> list[str]:
        out, seen = [], set()
        cur = self.concepts.get(cid, {}).get("est_un")
        while cur and cur not in seen:
            out.append(cur)
            seen.add(cur)
            cur = self.concepts.get(cur, {}).get("est_un")
        return out

    def is_a(self, cid: str, parent: str) -> bool:
        return cid == parent or parent in self.ancestors(cid)

    def descendants(self, cid: str) -> list[str]:
        return [c for c in self.concepts if c != cid and cid in self.ancestors(c)]

    def definition_of_term(self, t: dict) -> str | None:
        if t.get("definition"):
            return t["definition"]
        c = self.concepts.get(t.get("concept") or "")
        return c.get("definition") if c else None

    def official(self, ref: str) -> dict | None:
        """ref = 'ademe.type_generateur_ch' -> nomenclature officielle."""
        return self.nomenclatures.get(f"immo:n:{ref}")

    def resolve_selector(self, referentiel: str, sel: dict) -> list:
        nom = self.official(referentiel)
        if not nom:
            return []
        out = []
        for v in nom["valeurs"]:
            lab = str(v["label"]).lower()
            cat = str(v.get("metadonnees", {}).get("categorie_open_data", ""))
            if sel.get("categorie") and cat not in sel["categorie"]:
                continue
            if any(w.lower() not in lab for w in sel.get("contient", [])):
                continue
            if sel.get("contient_un") and not any(w.lower() in lab for w in sel["contient_un"]):
                continue
            if any(w.lower() in lab for w in sel.get("exclut", [])):
                continue
            out.append(v["code"])
        return out

    def mapping_codes(self, concept: dict) -> dict[str, list]:
        res: dict[str, list] = {}
        for m in concept.get("mapping", []):
            codes = m.get("codes") or self.resolve_selector(m["referentiel"], m.get("selecteur", {}))
            res.setdefault(m["referentiel"], [])
            res[m["referentiel"]] += [c for c in codes if c not in res[m["referentiel"]]]
        return res

    def admissible_energies(self, concept_id: str, table: str) -> list[int] | None:
        """Énergies admissibles d'un générateur, dérivées de la colonne enum_type_energie_id ADEME."""
        codes = self.mapping_codes(self.concepts.get(concept_id, {})).get(table)
        if not codes:
            return None
        nom = self.official(table)
        energies: set[int] = set()
        for v in nom["valeurs"]:
            if v["code"] in codes:
                raw = str(v.get("metadonnees", {}).get("enum_type_energie_id", ""))
                energies |= {int(x) for x in raw.split("|") if x.strip().isdigit()}
        return sorted(energies) or None


def load_pack(pack_dir: Path | str = ROOT / "packs" / "immobilier") -> Pack:
    pack_dir = Path(pack_dir)
    p = Pack(root=pack_dir, manifest=load_yaml(pack_dir / "pack.yaml"))
    for it in items(pack_dir / "sources" / "registry.yaml", "sources"):
        p._put(p.sources, it, "source")
    for it in items(pack_dir / "ontology", "concepts"):
        p._put(p.concepts, it, "concept")
    for it in items(pack_dir / "ontology" / "relations.yaml", "relations"):
        p.relations[it["id"]] = it
    for sub in ("officielles", "terrain"):
        d = pack_dir / "nomenclatures" / sub
        if d.exists():
            for f in sorted(d.glob("*.json")) + sorted(d.glob("*.yaml")):
                data = load_any(f)
                docs = data.get("nomenclatures", [data]) if isinstance(data, dict) else []
                for doc in docs:
                    doc.setdefault("_fichier", str(f.relative_to(ROOT)))
                    p._put(p.nomenclatures, doc, "nomenclature")
    if (pack_dir / "lexicon").exists():
        for it in items(pack_dir / "lexicon", "termes"):
            p._put(p.terms, it, "terme")
    if (pack_dir / "rules").exists():
        for it in items(pack_dir / "rules", "regles"):
            p._put(p.rules, it, "regle")
    if (pack_dir / "kb").exists():
        for f in sorted((pack_dir / "kb").rglob("*.md")):
            if f.name.startswith("README"):
                continue
            meta, body = load_markdown(f)
            meta["_corps"] = body
            meta["_fichier"] = str(f.relative_to(ROOT))
            p._put(p.kb, meta, "fiche")
    for jeu in ("dev", "test"):
        d = pack_dir / "corpus" / jeu
        if d.exists():
            for it in items(d, "cas"):
                p._put(p.testcases, it, "cas")
    return p
