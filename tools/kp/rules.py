"""Moteur de validation déterministe d'un relevé (sans LLM, sans réseau).

Deux sources de signalements :
1. contrôles AUTOMATIQUES dérivés du dictionnaire de données (type, domaine, unité, plages,
   nomenclature, références, statut, corrections, provenance, champs obligatoires) ;
2. RÈGLES déclaratives (packs/*/rules/*.yaml) exprimées dans le langage restreint de tools/kp/expr.py.

Aucun signalement ne modifie le relevé : le moteur renvoie des constats et, au plus, une question.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .expr import ExprError, check, evaluate
from .io import load_yaml
from .pack import Pack

NIVEAUX = ["impossibilite", "anomalie_probable", "inhabituel", "manquant", "ambiguite"]
PRESENT = ("renseigne", "a_confirmer")
_PARAM = re.compile(r"\{([a-z_0-9]+)\}")
SRC_KP = "src:redaction-kp"
SRC_GUIDE = "src:cerema-dhup-guide-dpe-v3-2024"


# ---------------------------------------------------------------------------- dictionnaire
@dataclass
class FieldDict:
    data: dict
    pack: Pack
    units: dict = field(default_factory=dict)

    @classmethod
    def load(cls, pack: Pack, path: Path | None = None) -> "FieldDict":
        path = path or pack.root / "schemas" / "releve_logement.fields.yaml"
        fd = cls(load_yaml(path), pack)
        nom = pack.nomenclatures.get("immo:n:terrain.unites")
        for v in (nom or {}).get("valeurs", []):
            fd.units[v["code"]] = v["metadonnees"]
        return fd

    @property
    def collections(self) -> dict:
        return self.data["collections"]

    def spec(self, col: str, f: str) -> dict | None:
        return self.collections.get(col, {}).get("champs", {}).get(f)

    def allowed_concepts(self, spec: dict) -> set[str]:
        if spec.get("valeurs"):
            base = set()
            for c in spec["valeurs"]:
                base |= {c, *self.pack.descendants(c)}
        else:
            base = {spec["racine"], *self.pack.descendants(spec["racine"])}
        for c in spec.get("valeurs_supplementaires", []):
            base |= {c, *self.pack.descendants(c)}
        return base


# ---------------------------------------------------------------------------- relevé
def wrap(x):
    """Forme abrégée des jeux d'essai : 20 -> {valeur: 20}, [20, 'cm'] -> {valeur: 20, unite: 'cm'}."""
    if isinstance(x, dict):
        return x
    if isinstance(x, list) and len(x) == 2 and isinstance(x[1], str) and not isinstance(x[0], (list, dict)):
        return {"valeur": x[0], "unite": x[1], "statut": "renseigne"}
    return {"valeur": x, "statut": "renseigne"}


def expand(releve: dict, fd: FieldDict) -> dict:
    out = {}
    for col, content in releve.items():
        if col == "meta":
            out[col] = content
            continue
        objs = content if isinstance(content, list) else [content]
        exp = []
        for i, o in enumerate(objs):
            e = {"id": o.get("id", f"{col}#{i + 1}")}
            for k, v in o.items():
                if k != "id":
                    e[k] = wrap(v)
            exp.append(e)
        out[col] = exp if isinstance(content, list) else exp[0]
    return out


class Context:
    """Fonctions exposées au langage d'expression pour un relevé donné."""

    def __init__(self, releve: dict, fd: FieldDict):
        self.r = releve
        self.fd = fd
        self.p = fd.pack
        self.index: dict[str, tuple[str, dict]] = {}
        for col, content in releve.items():
            if col == "meta":
                continue
            for o in content if isinstance(content, list) else [content]:
                self.index[o.get("id")] = (col, o)
        gel = str(self.p.manifest.get("date_gel_connaissances", "2026"))[:4]
        self.annee_gel = int(gel)
        visite = str((releve.get("meta") or {}).get("date_visite", ""))[:4]
        self.annee_ref = int(visite) if visite.isdigit() else self.annee_gel
        self._energy_codes = {}
        for cid, c in self.p.concepts.items():
            for code in self.p.mapping_codes(c).get("ademe.type_energie", []):
                self._energy_codes.setdefault(cid, set()).add(code)

    # --- accès aux champs -------------------------------------------------------------
    @staticmethod
    def w(o, f):
        return (o or {}).get(f) if isinstance(o, dict) else None

    def status_of(self, o, f) -> str:
        w = self.w(o, f)
        if not isinstance(w, dict):
            return "non_renseigne"
        if "statut" in w:
            return w["statut"]
        return "renseigne" if (w.get("valeur") is not None or w.get("nomenclature")) else "non_renseigne"

    def value_of(self, o, f):
        w = self.w(o, f)
        if not isinstance(w, dict) or self.status_of(o, f) not in PRESENT:
            return None
        if w.get("valeur") is not None:
            return w["valeur"]
        nom = w.get("nomenclature")
        return nom.get("code") if nom else None

    def si_of(self, o, f, col=None):
        """Valeur convertie dans l'unité de référence du champ ; None si conversion impossible."""
        val = self.value_of(o, f)
        if not isinstance(val, (int, float)) or isinstance(val, bool):
            return None
        col = col or self.col_of(o)
        spec = self.fd.spec(col, f) if col else None
        w = self.w(o, f)
        u = w.get("unite")
        if not spec or spec["type"] != "nombre":
            return val
        if u is None:
            return None if w.get("canal") == "dicte" else val
        meta = self.fd.units.get(u)
        if not meta or meta["dimension"] != spec["dimension"]:
            return None
        ref = self.fd.units.get(spec["unite"])
        return val * meta["facteur"] / (ref["facteur"] if ref else 1)

    def col_of(self, o):
        hit = self.index.get((o or {}).get("id"))
        return hit[0] if hit else None

    # --- ontologie / référentiels ------------------------------------------------------
    def is_a(self, x, c) -> bool:
        return isinstance(x, str) and x in self.p.concepts and self.p.is_a(x, c)

    def kind_paroi(self, c):
        for k, root in (("mur", "immo:c:mur"), ("plancher_bas", "immo:c:plancher_bas"), ("plancher_haut", "immo:c:plancher_haut")):
            if self.is_a(c, root):
                return k
        return None

    def adjacence_autorisee(self, adj, kind):
        """True/False selon ademe.type_adjacence.type_paroi_autorise ; None si indéterminable."""
        if not adj or not kind or adj not in self.p.concepts:
            return None
        codes = self.p.mapping_codes(self.p.concepts[adj]).get("ademe.type_adjacence")
        if not codes:
            return None
        nom = self.p.official("ademe.type_adjacence")
        ok = [kind in str(v.get("metadonnees", {}).get("type_paroi_autorise", "")).split("|")
              for v in nom["valeurs"] if v["code"] in codes]
        return any(ok) if ok else None

    def energie_admissible(self, gen, energie, table):
        """True/False selon la colonne enum_type_energie_id ADEME ; None si indéterminable."""
        if not gen or not energie:
            return None
        adm = self.p.admissible_energies(gen, table)
        codes = self._energy_codes.get(energie)
        if not adm or not codes:
            return None
        return bool(set(adm) & codes)

    def periode_de(self, annee):
        if not isinstance(annee, int):
            return None
        for v in self.p.nomenclatures["immo:n:terrain.annee_vers_periode"]["valeurs"]:
            m = v["metadonnees"]
            if m.get("annee_min", -10**9) <= annee <= m.get("annee_max", 10**9):
                return v["code"]
        return None

    # --- environnement d'évaluation ------------------------------------------------------
    def env(self, o, col):
        objs = lambda c: (lambda x: x if isinstance(x, list) else [x])(self.r.get(c, []))  # noqa: E731
        bien = self.r.get("bien") or {}
        return {
            "o": o,
            "v": lambda f: self.value_of(o, f),
            "has": lambda f: self.value_of(o, f) is not None,
            "status": lambda f: self.status_of(o, f),
            "unit": lambda f: (self.w(o, f) or {}).get("unite"),
            "prov": lambda f: (self.w(o, f) or {}).get("provenance"),
            "canal": lambda f: (self.w(o, f) or {}).get("canal"),
            "conf": lambda f: (self.w(o, f) or {}).get("confiance"),
            "extrait": lambda f: (self.w(o, f) or {}).get("extrait") or "",
            "contient": lambda txt, motif: isinstance(txt, str) and motif.lower() in txt.lower(),
            "si": lambda f: self.si_of(o, f, col),
            "ref": lambda f: (self.index.get(self.value_of(o, f)) or (None, None))[1],
            "corr_sens": lambda f: any(c.get("change_sens") for c in (self.w(o, f) or {}).get("corrections", [])),
            "objs": objs,
            "rv": lambda x, f: self.value_of(x, f),
            "rhas": lambda x, f: self.value_of(x, f) is not None,
            "rsi": lambda x, f: self.si_of(x, f),
            "rid": lambda x: (x or {}).get("id"),
            "rref": lambda x, f: (self.index.get(self.value_of(x, f)) or (None, None))[1],
            "bien": lambda f: self.value_of(bien, f),
            "bien_si": lambda f: self.si_of(bien, f, "bien"),
            "is_a": self.is_a,
            "any_a": lambda x, cs: any(self.is_a(x, c) for c in cs),
            "between": lambda x, a, b: isinstance(x, (int, float)) and a <= x <= b,
            "kind_paroi": self.kind_paroi,
            "adjacence_autorisee": self.adjacence_autorisee,
            "energie_admissible": self.energie_admissible,
            "periode_de": self.periode_de,
            "annee_gel": self.annee_gel,
            "annee_ref": self.annee_ref,
            "nz": lambda x: 0 if x is None else x,
        }


# noms exposés au langage (vérification statique des règles)
ENV_NAMES = {
    "o", "v", "has", "status", "unit", "prov", "canal", "conf", "extrait", "contient", "annee_ref", "si", "ref", "corr_sens", "objs", "rv", "rhas", "rsi",
    "rid", "rref", "bien", "bien_si", "is_a", "any_a", "between", "kind_paroi", "adjacence_autorisee",
    "energie_admissible", "periode_de", "annee_gel", "nz",
}


# ---------------------------------------------------------------------------- signalements
def _sig(regle, niveau, famille, col, o, champs, message, question=None, sources=None, ctx=None):
    vals = {}
    for c in champs:
        w = (o or {}).get(c) if isinstance(o, dict) else None
        if isinstance(w, dict):
            vals[c] = {k: w[k] for k in ("valeur", "unite", "statut", "provenance") if k in w}
    return {"regle": regle, "niveau": niveau, "famille": famille, "collection": col,
            "objet": (o or {}).get("id") if isinstance(o, dict) else None, "champs": list(champs),
            "valeurs": vals, "message": message, "question": question, "sources": sources or [SRC_KP]}


def _fmt(template, o, ctx):
    if not template:
        return template

    def rep(m):
        f = m.group(1)
        if f == "id":
            return str((o or {}).get("id"))
        w = (o or {}).get(f) if isinstance(o, dict) else None
        if isinstance(w, dict):
            val = w.get("valeur")
            if isinstance(val, str) and val in ctx.p.concepts:
                val = ctx.p.concepts[val].get("label", val)
            return f"{val}{(' ' + w['unite']) if w.get('unite') else ''}"
        return ""

    return _PARAM.sub(rep, template)


def auto_checks(ctx: Context, fin_releve: bool = True) -> list[dict]:
    out = []
    fd, p = ctx.fd, ctx.p
    for col, spec_col in fd.collections.items():
        content = ctx.r.get(col)
        if content is None:
            continue
        for o in content if isinstance(content, list) else [content]:
            for f, w in o.items():
                if f == "id":
                    continue
                spec = fd.spec(col, f)
                if spec is None:
                    out.append(_sig("immo:r:auto.champ_inconnu", "anomalie_probable", "reference", col, o, [f],
                                    f"Champ « {f} » inconnu pour la collection « {col} »."))
                    continue
                if not isinstance(w, dict):
                    out.append(_sig("immo:r:auto.format", "impossibilite", "reference", col, o, [f],
                                    f"« {f} » n'est pas une valeur enveloppée."))
                    continue
                out += _check_field(ctx, col, o, f, w, spec)
            if fin_releve:
                env = ctx.env(o, col)
                for f, spec in spec_col["champs"].items():
                    ob = spec.get("obligatoire", "non")
                    if ob == "non" or ctx.status_of(o, f) != "non_renseigne":
                        continue
                    try:
                        req = ob == "toujours" or bool(evaluate(ob, env))
                    except (ExprError, TypeError) as e:  # pragma: no cover
                        raise ExprError(f"obligation {col}.{f} : {e}") from None
                    if req:
                        out.append(_sig(f"immo:r:auto.manquant.{col}.{f}", "manquant", "manquant", col, o, [f],
                                        f"{spec['label']} : information requise non renseignée"
                                        + ("" if ob == "toujours" else " (requise dans ce contexte)") + ".",
                                        question=f"{spec['label']} ?",
                                        sources=[s["id"] for s in spec.get("sources", [])] or [SRC_KP]))
    return out


def _disp(ctx, val, unite=None):
    if isinstance(val, str) and val in ctx.p.concepts:
        val = ctx.p.concepts[val].get("label", val)
    return f"{val}{(' ' + unite) if unite else ''}"


def _check_field(ctx, col, o, f, w, spec):
    out, t = [], spec["type"]
    st = ctx.status_of(o, f)
    label = spec["label"]
    if st == "contradictoire":
        alts = ", ".join(_disp(ctx, a.get("valeur"), a.get("unite")) for a in w.get("alternatives", []))
        out.append(_sig("immo:r:auto.contradiction", "anomalie_probable", "contradiction", col, o, [f],
                        f"{label} : valeurs contradictoires ({alts}).", question=f"{label} : quelle valeur retenir ({alts}) ?"))
    elif st == "a_confirmer":
        out.append(_sig("immo:r:auto.a_confirmer", "ambiguite", "ambiguite", col, o, [f],
                        f"{label} : valeur donnée avec un doute ({_disp(ctx, w.get('valeur'), w.get('unite'))}).",
                        question=f"{label} : confirmez-vous {_disp(ctx, w.get('valeur'), w.get('unite'))} ?"))
    for c in w.get("corrections", []):
        if c.get("auteur") == "systeme" and not c.get("change_sens"):
            out.append(_sig("immo:r:auto.correction_systeme", "ambiguite", "correction_contextuelle", col, o, [f],
                            f"{label} : valeur corrigée par le traitement ({_disp(ctx, c.get('de'))} → {_disp(ctx, c.get('vers'))}) — {c.get('raison', 'raison non indiquée')}.",
                            question=f"{label} : confirmez-vous « {_disp(ctx, c.get('vers'))} » ?"))
        if c.get("change_sens"):
            out.append(_sig("immo:r:auto.correction_change_sens", "ambiguite", "correction_contextuelle", col, o, [f],
                            f"{label} : une correction a changé le sens ({_disp(ctx, c.get('de'))} → {_disp(ctx, c.get('vers'))}, {c.get('auteur')}).",
                            question=f"{label} : confirmez-vous « {_disp(ctx, c.get('vers'))} » (et non « {_disp(ctx, c.get('de'))} ») ?"))
    if w.get("provenance") == "declare":
        out.append(_sig("immo:r:auto.provenance_declaree", "anomalie_probable", "provenance", col, o, [f],
                        f"{label} : information déclarée oralement — non recevable comme relevé sans justificatif ni constat.",
                        question=f"{label} : existe-t-il un justificatif ou un constat ?",
                        sources=[SRC_GUIDE]))
    val = ctx.value_of(o, f)
    if val is None:
        return out
    if t in ("nombre", "entier", "annee"):
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            return out + [_sig("immo:r:auto.type", "impossibilite", "reference", col, o, [f], f"{label} : valeur non numérique ({val!r}).")]
        if t in ("entier", "annee") and val != int(val):
            out.append(_sig("immo:r:auto.type", "impossibilite", "reference", col, o, [f], f"{label} : un entier est attendu ({val})."))
        x = val
        if t == "annee" and val > ctx.annee_ref:
            return out + [_sig("immo:r:auto.annee_future", "impossibilite", "coherence_technique", col, o, [f],
                               f"{label} : {val} est postérieure à l'année de la visite ({ctx.annee_ref}).",
                               question=f"{label} : quelle année ?")]
        if t == "nombre":
            u = w.get("unite")
            if u is not None and u not in ctx.fd.units:
                return out + [_sig("immo:r:auto.unite_inconnue", "anomalie_probable", "unite", col, o, [f], f"{label} : unité « {u} » inconnue.")]
            if u is not None and ctx.fd.units[u]["dimension"] != spec["dimension"]:
                return out + [_sig("immo:r:auto.unite_dimension", "anomalie_probable", "unite", col, o, [f],
                                   f"{label} : unité « {u} » incompatible avec une grandeur de type {spec['dimension']} (attendu : {spec['unite']}).",
                                   question=f"{label} : quelle unité ({spec['unite']}) ?")]
            x = ctx.si_of(o, f, col)
            if x is None:
                return out + [_sig("immo:r:auto.unite_absente", "ambiguite", "unite", col, o, [f],
                                   f"{label} : valeur {val} dictée sans unité.", question=f"{label} : {val} en quelle unité ?")]
        lo, hi = spec.get("plage_physique", [None, None])
        if lo is not None and not lo <= x <= hi:
            out.append(_sig("immo:r:auto.plage_physique", "impossibilite", "coherence_technique", col, o, [f],
                            f"{label} : {val}{(' ' + w['unite']) if w.get('unite') else ''} hors des valeurs possibles ([{lo} ; {hi}] {spec.get('unite', '')}).",
                            question=f"{label} : la valeur {val} est-elle correcte (unité, transcription) ?"))
        else:
            lo, hi = spec.get("plage_plausible", [None, None])
            if lo is not None and not lo <= x <= hi:
                out.append(_sig("immo:r:auto.plage_plausible", "inhabituel", "coherence_technique", col, o, [f],
                                f"{label} : {val}{(' ' + w['unite']) if w.get('unite') else ''} inhabituel (plage usuelle [{lo} ; {hi}] {spec.get('unite', '')}).",
                                question=f"{label} : confirmez-vous {val}{(' ' + w['unite']) if w.get('unite') else ''} ?"))
    elif t == "booleen" and not isinstance(val, bool):
        out.append(_sig("immo:r:auto.type", "impossibilite", "reference", col, o, [f], f"{label} : oui/non attendu ({val!r})."))
    elif t == "concept":
        if not isinstance(val, str) or val not in ctx.p.concepts:
            out.append(_sig("immo:r:auto.concept_inconnu", "impossibilite", "reference", col, o, [f], f"{label} : concept inconnu ({val!r})."))
        elif val not in ctx.fd.allowed_concepts(spec):
            out.append(_sig("immo:r:auto.domaine", "anomalie_probable", "association_douteuse", col, o, [f],
                            f"{label} : « {ctx.p.concepts[val].get('label', val)} » n'est pas une valeur attendue pour ce champ.",
                            question=f"{label} : « {ctx.p.concepts[val].get('label', val)} » est-il bien ce qui a été dit ?"))
    elif t == "code":
        nom = ctx.p.official(spec["nomenclature"])
        if nom and val not in {v["code"] for v in nom["valeurs"]}:
            out.append(_sig("immo:r:auto.code_inconnu", "impossibilite", "reference", col, o, [f],
                            f"{label} : code {val!r} absent de la nomenclature {spec['nomenclature']}."))
    elif t == "ref":
        hit = ctx.index.get(val)
        if hit is None or (spec["cible"] != "*" and hit[0] != spec["cible"]):
            out.append(_sig("immo:r:auto.reference", "impossibilite", "reference", col, o, [f],
                            f"{label} : l'objet « {val} » n'existe pas dans « {spec['cible']} »."))
    elif t == "texte":
        if not isinstance(val, str):
            out.append(_sig("immo:r:auto.type", "impossibilite", "reference", col, o, [f], f"{label} : texte attendu."))
        elif spec.get("motif") and not re.match(spec["motif"], val):
            out.append(_sig("immo:r:auto.format", "anomalie_probable", "reference", col, o, [f], f"{label} : format inattendu ({val!r})."))
    return out


def run_rules(ctx: Context, rules: list[dict], only: str | None = None) -> list[dict]:
    out = []
    for r in rules:
        if only and r["id"] != only:
            continue
        portee = r["portee"]
        if portee == "releve":
            targets = [(None, None)]
        else:
            content = ctx.r.get(portee)
            if content is None:
                continue
            targets = [(portee, o) for o in (content if isinstance(content, list) else [content])]
        for col, o in targets:
            env = ctx.env(o, col)
            try:
                if r.get("filtre") and not evaluate(r["filtre"], env):
                    continue
                if not evaluate(r["condition"], env):
                    continue
            except (TypeError, ZeroDivisionError) as e:
                raise ExprError(f"{r['id']} : erreur d'évaluation ({e})") from None
            out.append(_sig(r["id"], r["niveau"], r.get("famille", "coherence_technique"), col, o, r.get("champs", []),
                            _fmt(r["message"], o, ctx), _fmt(r.get("suggestion_question"), o, ctx),
                            [s["id"] for s in r["sources"]], ctx))
    return out


def validate_releve(releve: dict, pack: Pack, fd: FieldDict | None = None, fin_releve: bool = True,
                    shorthand: bool = False) -> list[dict]:
    fd = fd or FieldDict.load(pack)
    if shorthand:
        releve = expand(releve, fd)
    ctx = Context(releve, fd)
    rules = [r for r in pack.rules.values()
             if fin_releve or not (r["portee"] == "releve" and r.get("famille") == "manquant")]
    sigs = auto_checks(ctx, fin_releve) + run_rules(ctx, rules)
    sigs.sort(key=lambda s: (NIVEAUX.index(s["niveau"]), s["collection"] or "", s["objet"] or ""))
    return sigs


def static_check_rule(r: dict) -> list[str]:
    errs = []
    for k in ("filtre", "condition"):
        if r.get(k):
            try:
                check(r[k], ENV_NAMES)
            except ExprError as e:
                errs.append(f"{r['id']}.{k} : {e}")
    return errs


def self_test_rule(r: dict, pack: Pack, fd: FieldDict) -> list[str]:
    """Exécute les jeux d'essai d'une règle : chaque cas « declenche » doit la déclencher, et inversement."""
    errs = []
    for attendu, cases in (("declenche", r["tests"]["declenche"]), ("ne_declenche_pas", r["tests"]["ne_declenche_pas"])):
        for i, case in enumerate(cases):
            if "releve" in case:
                rel = case["releve"]
            else:
                col = case.get("collection", r["portee"])
                card = fd.collections.get(col, {}).get("cardinalite")
                rel = dict(case.get("contexte", {}))
                rel[col] = case["objet"] if card == "un" else [dict({"id": "t"}, **case["objet"])]
            rel = expand(rel, fd)
            ctx = Context(rel, fd)
            try:
                hits = run_rules(ctx, [r])
            except ExprError as e:
                errs.append(str(e))
                continue
            if (attendu == "declenche") != bool(hits):
                errs.append(f"{r['id']} : cas {attendu}[{i}] {'non déclenché' if attendu == 'declenche' else 'déclenché à tort'}")
    return errs
