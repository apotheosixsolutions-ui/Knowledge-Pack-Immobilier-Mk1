"""Chargement d'un pack (niveau B) et de ses extensions (niveau C) en mémoire.

Le Pack expose des index par identifiant ; il résout les sélecteurs de correspondance ADEME
et l'héritage des définitions (terme -> concept). Aucune écriture.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .io import ROOT, items, load_any, load_markdown, load_yaml, rel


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
    if (pack_dir / "sources" / "registry.yaml").exists():
        for it in items(pack_dir / "sources" / "registry.yaml", "sources"):
            p._put(p.sources, it, "source")
    if (pack_dir / "ontology").exists():
        for it in items(pack_dir / "ontology", "concepts"):
            p._put(p.concepts, it, "concept")
    if (pack_dir / "ontology" / "relations.yaml").exists():
        for it in items(pack_dir / "ontology" / "relations.yaml", "relations"):
            p.relations[it["id"]] = it
    for sub in ("officielles", "terrain"):
        d = pack_dir / "nomenclatures" / sub
        if d.exists():
            for f in sorted(d.glob("*.json")) + sorted(d.glob("*.yaml")):
                data = load_any(f)
                docs = data.get("nomenclatures", [data]) if isinstance(data, dict) else []
                for doc in docs:
                    doc.setdefault("_fichier", rel(f))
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
            meta["_fichier"] = rel(f)
            p._put(p.kb, meta, "fiche")
    for jeu in ("dev", "test"):
        d = pack_dir / "corpus" / jeu
        if d.exists():
            for it in items(d, "cas"):
                p._put(p.testcases, it, "cas")
    return p


# ---------------------------------------------------------------------------- niveau C

EXT_INDEXES = ("sources", "concepts", "nomenclatures", "terms", "rules", "kb", "testcases")
_VARIANT_KEYS = ("synonymes", "abreviations", "variantes_orthographiques", "variantes_orales", "confusions", "exemples")


class ExtensionError(ValueError):
    pass


def _ver(v: str) -> tuple:
    return tuple(int(x) for x in v.split("-")[0].split("."))


def apply_extension(base: Pack, ext_dir: Path | str) -> Pack:
    """Superpose un pack d'extension (niveau C) à un pack de niveau B, en place.

    Règles (vérifiées, sinon ExtensionError) :
    - manifeste de l'extension : `niveau: C`, `etend: [{pack: <id B>, version_min, version_max_exclue?}]`
      compatible avec la version du pack de base, et un `prefixe_id` propre ;
    - tout nouvel élément porte le préfixe de l'extension (ex. `cab:t:...`) et ne réutilise aucun
      identifiant existant ;
    - un élément portant `complete: <id B>` AJOUTE ses variantes / exemples / sources à l'élément B
      (rien n'est retiré, chaque ajout est marqué `_extension`) ;
    - une modification d'un élément B passe uniquement par `surcharges` dans le manifeste
      ({cible, champ, valeur, justification}) : elle est appliquée et tracée dans `base.surcharges`.
    Une extension ne peut donc jamais supprimer silencieusement une connaissance du niveau B.
    """
    ext_dir = Path(ext_dir)
    ext = load_pack(ext_dir)
    m = ext.manifest
    bid, bver = base.manifest.get("id"), base.manifest.get("version", "0.0.0")
    if m.get("niveau") != "C":
        raise ExtensionError(f"{ext_dir} : niveau C attendu")
    ok = [e for e in m.get("etend", []) or [] if e.get("pack") == bid
          and _ver(e["version_min"]) <= _ver(bver)
          and (not e.get("version_max_exclue") or _ver(bver) < _ver(e["version_max_exclue"]))]
    if not ok:
        raise ExtensionError(f"{ext_dir} : n'étend pas {bid} en version {bver}")
    prefix = m.get("prefixe_id")
    if not prefix or prefix == base.manifest.get("prefixe_id"):
        raise ExtensionError(f"{ext_dir} : prefixe_id propre requis (différent de {base.manifest.get('prefixe_id')})")
    if not hasattr(base, "surcharges"):
        base.surcharges = []          # type: ignore[attr-defined]
        base.extensions = []          # type: ignore[attr-defined]
    for name in EXT_INDEXES:
        src, dst = getattr(ext, name), getattr(base, name)
        for iid, it in src.items():
            if it.get("complete"):
                tgt = dst.get(it["complete"])
                if tgt is None:
                    raise ExtensionError(f"{iid} : complete un élément inconnu {it['complete']}")
                for k in _VARIANT_KEYS + ("sources",):
                    if it.get(k):
                        tgt[k] = list(tgt.get(k) or []) + [dict(v, _extension=m["id"]) if isinstance(v, dict) else v
                                                           for v in it[k]]
                continue
            if not iid.startswith(prefix + ":"):
                raise ExtensionError(f"{iid} : identifiant hors du préfixe de l'extension ({prefix}:)")
            if iid in dst:
                raise ExtensionError(f"{iid} : identifiant déjà présent dans le pack de base")
            dst[iid] = dict(it, _extension=m["id"])
    for s in m.get("surcharges", []) or []:
        tgt = next((getattr(base, n)[s["cible"]] for n in EXT_INDEXES if s["cible"] in getattr(base, n)), None)
        if tgt is None:
            raise ExtensionError(f"surcharge : cible inconnue {s['cible']}")
        if not s.get("justification"):
            raise ExtensionError(f"surcharge de {s['cible']} sans justification")
        base.surcharges.append({"extension": m["id"], "cible": s["cible"], "champ": s["champ"],
                                "avant": tgt.get(s["champ"]), "apres": s["valeur"], "justification": s["justification"]})
        tgt[s["champ"]] = s["valeur"]
    base.extensions.append({"id": m["id"], "version": m.get("version"), "chemin": str(ext_dir)})
    return base
